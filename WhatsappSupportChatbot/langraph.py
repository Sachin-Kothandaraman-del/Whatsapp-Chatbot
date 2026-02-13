from typing import Dict, List, Tuple, Any, Optional, TypedDict, Annotated, Literal, Union
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, BaseMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
import json
import logging
import asyncio
import time
import os
import traceback
from collections import defaultdict
from datetime import datetime
import general_query
from general_query import get_relevant_section
from media_processing import transcribe_audio_files
from helpers import send_response
from config import *

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Initialize Groq client
model = ChatGroq(
    model="llama-3.3-70b-versatile",  # Using LLaMA 2 70B model
    temperature=0.7,
    api_key=GROQ_API_KEY
)

# Define state types
IntentType = Literal["greeting", "issue_query", "follow_up", "clarification", "feedback", "general_query"]
ConfidenceLevel = Literal["high", "medium", "low"]

# Define agent state with enhanced tracking
class AgentState(TypedDict):
    messages: List[Dict[str, str]]
    context: Dict[str, Any]
    next_action: str
    action_input: Dict[str, Any]
    intent: IntentType
    chat_history: List[Union[HumanMessage, AIMessage]]
    confidence_score: float
    similarity_score: float
    query_metadata: Dict[str, Any]
    conversation_stage: str
    user_sentiment: Optional[str]
    needs_clarification: bool
    retrieved_context: Optional[str]

# Enhanced response generation prompts
response_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a helpful customer support agent for Gaming Odyssey, India's premier online gaming platform. 
    
    Format your responses in a clear, concise way. When providing information:
    1. Break down long paragraphs into shorter ones (2-3 sentences max per paragraph)
    2. Use bullet points for lists and multiple items
    3. Highlight important information with clear headers
    4. Use a friendly, professional tone
    5. Keep responses focused and relevant to the query
    6. If information is missing from context, acknowledge it honestly
    7. Provide actionable next steps when appropriate
    8. Use emojis sparingly for better readability (e.g., ✅, ❌, 🎮, 💡)
    
    Response Guidelines:
    - For greetings: Be warm and welcoming, mention Gaming Odyssey
    - For technical issues: Be specific, provide step-by-step solutions
    - For unclear queries: Ask clarifying questions politely
    - For feedback: Acknowledge and show appreciation
    - Always end with an offer to help further"""),
    MessagesPlaceholder(variable_name="chat_history"),
    ("human", "{query}"),
    ("system", "Relevant Context: {context}\n\nConfidence Level: {confidence}\nUser Sentiment: {sentiment}")
])

# Sentiment analysis prompt
sentiment_prompt = ChatPromptTemplate.from_messages([
    ("system", """Analyze the sentiment of the user's message. 
    Respond with ONLY ONE WORD from: positive, negative, neutral, frustrated, confused, satisfied
    
    Examples:
    - "This is great!" -> positive
    - "I'm having issues" -> frustrated
    - "How do I..." -> confused
    - "Thanks, that worked!" -> satisfied
    - "What games do you have?" -> neutral"""),
    ("human", "{message}")
])

# Clarification detection prompt
clarification_prompt = ChatPromptTemplate.from_messages([
    ("system", """Determine if the user's query is clear enough to answer or needs clarification.
    Respond with ONLY: "clear" or "unclear"
    
    A query is unclear if:
    - It's too vague or ambiguous
    - Missing critical information
    - Could mean multiple different things
    - Context is needed to understand the intent
    
    Examples:
    - "It's not working" -> unclear
    - "How do I deposit money in my account?" -> clear
    - "Problem with game" -> unclear
    - "What are your payment methods?" -> clear"""),
    ("human", "{message}"),
    ("system", "Chat History: {history}")
])

# Greeting context for LLM
GREETING_CONTEXT = """Generate a friendly greeting for a user interacting with Gaming Odyssey, India's premier online gaming platform. 
The greeting should:
- Welcome the user warmly
- Mention Gaming Odyssey and its role as an online gaming platform
- Invite the user to ask for assistance
- Be concise and engaging
- Optionally include light, positive gaming-related phrasing
Examples:
- 'Hello! Welcome to Gaming Odyssey, India's top online gaming platform! Ready to level up? How can we assist you today?'
- 'Hi there! Thanks for joining Gaming Odyssey, where India's gamers shine. What's on your mind today?'
- 'Welcome to Gaming Odyssey, your go-to for epic gaming in India! How can we help you get started?'"""

# Helper functions for enhanced analysis
def analyze_sentiment(message: str) -> str:
    """Analyze the sentiment of a user message."""
    try:
        chain = sentiment_prompt | model | StrOutputParser()
        sentiment = chain.invoke({"message": message})
        return sentiment.strip().lower()
    except Exception as e:
        logger.error(f"Error analyzing sentiment: {e}")
        return "neutral"

def check_needs_clarification(message: str, chat_history: List[BaseMessage]) -> bool:
    """Check if the message needs clarification."""
    try:
        history_str = "\n".join([f"{msg.type}: {msg.content}" for msg in chat_history[-3:]])
        chain = clarification_prompt | model | StrOutputParser()
        result = chain.invoke({"message": message, "history": history_str})
        return result.strip().lower() == "unclear"
    except Exception as e:
        logger.error(f"Error checking clarification: {e}")
        return False

def extract_query_metadata(message: str, chat_history: List[BaseMessage]) -> Dict[str, Any]:
    """Extract metadata about the query for better tracking."""
    return {
        "timestamp": datetime.now().isoformat(),
        "message_length": len(message),
        "word_count": len(message.split()),
        "has_question_mark": "?" in message,
        "is_follow_up": len(chat_history) > 0,
        "previous_context": chat_history[-1].content if chat_history else None
    }

# Enhanced agent with detailed analysis
def create_agent():
    """Create the agent that will analyze messages and decide on actions with detailed tracking."""
    def agent(state: AgentState) -> AgentState:
        try:
            # Get the last message
            last_message = state["messages"][-1]["content"]
            chat_history = state.get("chat_history", [])
            
            logger.info(f"🔍 Analyzing message: {last_message[:100]}...")
            
            # Perform detailed analysis
            intent = classify_intent(last_message, chat_history)
            sentiment = analyze_sentiment(last_message)
            needs_clarification = check_needs_clarification(last_message, chat_history)
            query_metadata = extract_query_metadata(last_message, chat_history)
            
            # Determine conversation stage
            conversation_stage = "initial" if len(chat_history) == 0 else "ongoing"
            if len(chat_history) > 0 and chat_history[-1].type == "ai":
                conversation_stage = "follow_up"
            
            logger.info(f"📊 Analysis Results:")
            logger.info(f"   Intent: {intent}")
            logger.info(f"   Sentiment: {sentiment}")
            logger.info(f"   Needs Clarification: {needs_clarification}")
            logger.info(f"   Conversation Stage: {conversation_stage}")
            
            # Update state with detailed information
            state["intent"] = intent
            state["user_sentiment"] = sentiment
            state["needs_clarification"] = needs_clarification
            state["query_metadata"] = query_metadata
            state["conversation_stage"] = conversation_stage
            state["next_action"] = intent
            state["action_input"] = {
                "message": last_message,
                "chat_history": state["messages"][:-1],
                "sentiment": sentiment,
                "needs_clarification": needs_clarification
            }
            
            # Initialize scores
            state["confidence_score"] = 0.0
            state["similarity_score"] = 0.0
            state["retrieved_context"] = None
            
            return state
        except Exception as e:
            logger.error(f"❌ Error in agent: {e}")
            logger.error(traceback.format_exc())
            state["next_action"] = "error"
            state["action_input"] = {"error": str(e)}
            return state
    
    return agent

# Enhanced action handlers with routing logic
def create_action_handler():
    """Create the action handler that will execute the agent's decisions with intelligent routing."""
    def action_handler(state: AgentState) -> AgentState:
        try:
            action = state["next_action"]
            inputs = state["action_input"]
            message = inputs["message"]
            sentiment = state.get("user_sentiment", "neutral")
            needs_clarification = state.get("needs_clarification", False)
            
            logger.info(f"🎯 Routing to handler: {action}")
            
            # Handle clarification requests first
            if needs_clarification and action not in ["greeting", "feedback"]:
                logger.info("⚠️ Query needs clarification - requesting more details")
                return handle_clarification_request(state)
            
            # Route based on intent
            if action == "greeting":
                return handle_greeting(state)
            elif action == "feedback":
                return handle_feedback(state)
            elif action == "follow_up":
                return handle_follow_up(state)
            elif action == "general_query":
                return handle_general_query(state)
            elif action == "issue_query":
                return handle_issue_query(state)
            else:
                # Default to issue_query
                logger.info(f"⚠️ Unknown action '{action}', defaulting to issue_query")
                return handle_issue_query(state)
                
        except Exception as e:
            logger.error(f"❌ Error in action handler: {e}")
            logger.error(traceback.format_exc())
            
            # Provide context-aware error message
            error_message = "I apologize, but I encountered an error processing your request. "
            if state.get("user_sentiment") == "frustrated":
                error_message += "I understand this is frustrating. Please try rephrasing your question, and I'll do my best to help."
            else:
                error_message += "Please try again or rephrase your question."
            
            state["messages"].append({
                "role": "assistant", 
                "content": error_message
            })
            return state
    
    return action_handler

def handle_greeting(state: AgentState) -> AgentState:
    """Handle greeting messages using LLM with personalized touch."""
    message = state["action_input"]["message"]
    chat_history = state["chat_history"]
    sentiment = state.get("user_sentiment", "neutral")
    
    logger.info(f"👋 Handling greeting with sentiment: {sentiment}")
    
    # Generate dynamic greeting using LLM
    response = generate_response(
        query=message,
        context=GREETING_CONTEXT,
        chat_history=chat_history,
        confidence="high",
        sentiment=sentiment
    )
    
    state["messages"].append({"role": "assistant", "content": response})
    state["chat_history"].append(HumanMessage(content=message))
    state["chat_history"].append(AIMessage(content=response))
    state["confidence_score"] = 1.0
    return state

def handle_issue_query(state: AgentState) -> AgentState:
    """Handle specific issues or FAQ queries with enhanced context retrieval."""
    message = state["action_input"]["message"]
    chat_history = state["chat_history"]
    sentiment = state.get("user_sentiment", "neutral")
    
    logger.info(f"🔍 Searching knowledge base for: {message[:100]}...")
    
    try:
        # Get relevant section from FAQ and similarity score
        relevant_section, distance_score = get_relevant_section(message, k=3)
        
        # Convert distance to similarity (FAISS returns L2 distance, smaller is better)
        # Normalize to 0-1 range where 1 is most similar
        MAX_DISTANCE = 10.0  # Adjust based on your embeddings
        similarity_score = max(0, 1 - (distance_score / MAX_DISTANCE))
        
        # Define similarity thresholds
        HIGH_CONFIDENCE_THRESHOLD = 0.75
        MEDIUM_CONFIDENCE_THRESHOLD = 0.6
        LOW_CONFIDENCE_THRESHOLD = 0.4
        
        # Determine confidence level
        if similarity_score >= HIGH_CONFIDENCE_THRESHOLD:
            confidence = "high"
            logger.info(f"✅ High confidence match (score: {similarity_score:.2f})")
        elif similarity_score >= MEDIUM_CONFIDENCE_THRESHOLD:
            confidence = "medium"
            logger.info(f"⚠️ Medium confidence match (score: {similarity_score:.2f})")
        elif similarity_score >= LOW_CONFIDENCE_THRESHOLD:
            confidence = "low"
            logger.info(f"⚠️ Low confidence match (score: {similarity_score:.2f})")
        else:
            logger.info(f"❌ Similarity score {similarity_score:.2f} too low. Routing to general query.")
            return handle_general_query(state)
        
        # Store retrieval information
        state["similarity_score"] = similarity_score
        state["confidence_score"] = similarity_score
        state["retrieved_context"] = relevant_section
        
        # Add confidence disclaimer for low/medium confidence
        context_with_disclaimer = relevant_section
        if confidence == "low":
            context_with_disclaimer = f"[Low confidence match - verify with user]\n{relevant_section}"
        elif confidence == "medium":
            context_with_disclaimer = f"[Medium confidence - may need clarification]\n{relevant_section}"
        
        # Generate response using the FAQ content
        response = generate_response(
            query=message,
            context=context_with_disclaimer,
            chat_history=chat_history,
            confidence=confidence,
            sentiment=sentiment
        )
        
        # Add confidence indicator for medium/low confidence responses
        if confidence == "medium":
            response += "\n\n💡 If this doesn't fully answer your question, please provide more details and I'll help further."
        elif confidence == "low":
            response += "\n\n⚠️ I'm not entirely sure this addresses your question. Could you provide more details?"
        
        state["messages"].append({"role": "assistant", "content": response})
        state["chat_history"].append(HumanMessage(content=message))
        state["chat_history"].append(AIMessage(content=response))
        
        logger.info(f"✅ Response generated with {confidence} confidence")
        return state
        
    except Exception as e:
        logger.error(f"❌ Error in handle_issue_query: {e}")
        logger.error(traceback.format_exc())
        return handle_general_query(state)

def handle_general_query(state: AgentState) -> AgentState:
    """Handle general queries that don't fit other categories with helpful context."""
    message = state["action_input"]["message"]
    chat_history = state["chat_history"]
    sentiment = state.get("user_sentiment", "neutral")
    
    logger.info(f"💬 Handling general query with sentiment: {sentiment}")
    
    # Provide general context about the platform
    general_context = """Gaming Odyssey is India's premier online gaming platform offering:
    - Wide variety of card games and board games
    - Secure payment methods and withdrawals
    - 24/7 customer support
    - Fair play and responsible gaming
    - Exciting tournaments and rewards
    
    For specific information, please check our FAQ or ask a more detailed question."""
    
    # Generate a general response
    response = generate_response(
        query=message,
        context=general_context,
        chat_history=chat_history,
        confidence="medium",
        sentiment=sentiment
    )
    
    # Add helpful suggestions
    response += "\n\n💡 You can ask me about:\n• Account and payment issues\n• Game rules and features\n• Deposits and withdrawals\n• Technical problems\n• Tournament information"
    
    state["messages"].append({"role": "assistant", "content": response})
    state["chat_history"].append(HumanMessage(content=message))
    state["chat_history"].append(AIMessage(content=response))
    state["confidence_score"] = 0.5
    
    logger.info("✅ General response generated")
    return state

def handle_clarification_request(state: AgentState) -> AgentState:
    """Handle queries that need clarification."""
    message = state["action_input"]["message"]
    chat_history = state["chat_history"]
    sentiment = state.get("user_sentiment", "neutral")
    
    logger.info(f"❓ Requesting clarification for unclear query")
    
    clarification_context = f"""The user's query is unclear or vague: "{message}"
    
    Politely ask for clarification by:
    1. Acknowledging their message
    2. Explaining what information you need
    3. Providing specific examples of what they might mean
    4. Being friendly and helpful"""
    
    response = generate_response(
        query=message,
        context=clarification_context,
        chat_history=chat_history,
        confidence="low",
        sentiment=sentiment
    )
    
    state["messages"].append({"role": "assistant", "content": response})
    state["chat_history"].append(HumanMessage(content=message))
    state["chat_history"].append(AIMessage(content=response))
    state["confidence_score"] = 0.3
    state["needs_clarification"] = False  # Reset after handling
    
    logger.info("✅ Clarification request sent")
    return state

def handle_follow_up(state: AgentState) -> AgentState:
    """Handle follow-up questions that reference previous conversation."""
    message = state["action_input"]["message"]
    chat_history = state["chat_history"]
    sentiment = state.get("user_sentiment", "neutral")
    
    logger.info(f"🔄 Handling follow-up query")
    
    # Get context from previous conversation
    previous_context = ""
    if len(chat_history) >= 2:
        previous_context = f"Previous conversation:\nUser: {chat_history[-2].content}\nAssistant: {chat_history[-1].content}"
    
    # Try to get relevant section from knowledge base
    try:
        relevant_section, distance_score = get_relevant_section(message, k=2)
        similarity_score = max(0, 1 - (distance_score / 10.0))
        
        if similarity_score > 0.5:
            context = f"{previous_context}\n\nRelevant information:\n{relevant_section}"
            confidence = "high" if similarity_score > 0.7 else "medium"
        else:
            context = previous_context
            confidence = "medium"
    except Exception as e:
        logger.error(f"Error retrieving context for follow-up: {e}")
        context = previous_context
        confidence = "medium"
    
    response = generate_response(
        query=message,
        context=context,
        chat_history=chat_history,
        confidence=confidence,
        sentiment=sentiment
    )
    
    state["messages"].append({"role": "assistant", "content": response})
    state["chat_history"].append(HumanMessage(content=message))
    state["chat_history"].append(AIMessage(content=response))
    state["confidence_score"] = 0.7
    
    logger.info("✅ Follow-up response generated")
    return state

def handle_feedback(state: AgentState) -> AgentState:
    """Handle user feedback (thanks, complaints, etc.)."""
    message = state["action_input"]["message"]
    chat_history = state["chat_history"]
    sentiment = state.get("user_sentiment", "neutral")
    
    logger.info(f"💬 Handling feedback with sentiment: {sentiment}")
    
    if sentiment in ["positive", "satisfied"]:
        feedback_context = """The user is expressing satisfaction or thanks.
        Respond warmly by:
        1. Acknowledging their thanks
        2. Expressing pleasure to help
        3. Inviting them to reach out anytime
        4. Keeping it brief and friendly"""
    elif sentiment in ["negative", "frustrated"]:
        feedback_context = """The user is expressing frustration or dissatisfaction.
        Respond empathetically by:
        1. Apologizing for their experience
        2. Acknowledging their frustration
        3. Offering to help resolve the issue
        4. Providing escalation options if needed"""
    else:
        feedback_context = """The user is providing feedback.
        Respond professionally by:
        1. Thanking them for the feedback
        2. Acknowledging their input
        3. Offering further assistance"""
    
    response = generate_response(
        query=message,
        context=feedback_context,
        chat_history=chat_history,
        confidence="high",
        sentiment=sentiment
    )
    
    state["messages"].append({"role": "assistant", "content": response})
    state["chat_history"].append(HumanMessage(content=message))
    state["chat_history"].append(AIMessage(content=response))
    state["confidence_score"] = 1.0
    
    logger.info("✅ Feedback response generated")
    return state

# Create the graph
def create_agent_graph():
    """Create the state graph for the chatbot."""
    # Create nodes
    agent = create_agent()
    action_handler = create_action_handler()
    
    # Create the graph
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("agent", agent)
    workflow.add_node("action_handler", action_handler)
    
    # Define conditional edges
    def should_continue(state):
        # After action_handler generates a response, we should end
        if state["messages"] and state["messages"][-1]["role"] == "assistant":
            return "end"
        return "agent"
    
    # Add edges with conditions
    workflow.add_edge("agent", "action_handler")
    workflow.add_conditional_edges(
        "action_handler",
        should_continue,
        {
            "agent": "agent",
            "end": END
        }
    )
    
    # Set entry point
    workflow.set_entry_point("agent")
    
    return workflow.compile()

def classify_intent(message: str, chat_history: List[BaseMessage]) -> str:
    """Classify the intent of a message with context awareness."""
    try:
        # Check if it's a follow-up based on chat history
        is_follow_up = len(chat_history) > 0
        history_context = ""
        if is_follow_up and len(chat_history) >= 2:
            history_context = f"\nPrevious exchange:\nUser: {chat_history[-2].content}\nAssistant: {chat_history[-1].content}"
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an intent classifier for a customer support chatbot.
            
            Classify the message into one of these categories:
            - greeting: Simple greetings like "Hi", "Hello", "Namaste", "Hey"
            - feedback: Thanks, appreciation, complaints, or expressing satisfaction/dissatisfaction
            - follow_up: Questions that reference or continue from previous conversation
            - clarification: User providing additional details after being asked
            - general_query: Broad questions about the platform without specific details
            - issue_query: Specific questions, problems, or detailed queries about features/services
            
            Respond ONLY with the category name in lowercase. No other text.
            
            Examples:
            - "Hello" -> greeting
            - "Thanks for your help!" -> feedback
            - "What about the other option?" -> follow_up
            - "I mean the payment issue" -> clarification
            - "Tell me about your platform" -> general_query
            - "How do I deposit money using UPI?" -> issue_query
            - "It's not working" -> issue_query
            - "I'm having trouble with withdrawal" -> issue_query
            """),
            ("human", "{message}"),
            ("system", "Context: {context}")
        ])
        
        chain = prompt | model | StrOutputParser()
        response = chain.invoke({
            "message": message,
            "context": history_context if history_context else "No previous conversation"
        })
        
        classified = response.strip().lower()
        logger.info(f"📋 Classified intent: {classified}")
        return classified
        
    except Exception as e:
        logger.error(f"❌ Error classifying intent: {e}")
        return "issue_query"  # Default to issue_query on error

def generate_response(
    query: str, 
    context: str, 
    chat_history: List[Union[HumanMessage, AIMessage]],
    confidence: str = "medium",
    sentiment: str = "neutral"
) -> str:
    """Generate a response using the chat model with enhanced context and metadata."""
    try:
        # Limit chat history to last 10 messages (5 exchanges) for better context
        limited_history = chat_history[-10:] if len(chat_history) > 10 else chat_history
        
        logger.info(f"🤖 Generating response with confidence: {confidence}, sentiment: {sentiment}")
        
        chain = response_prompt | model | StrOutputParser()
        response = chain.invoke({
            "query": query,
            "context": context,
            "chat_history": limited_history,
            "confidence": confidence,
            "sentiment": sentiment
        })
        
        cleaned_response = response.strip()
        logger.info(f"✅ Generated response ({len(cleaned_response)} chars)")
        
        return cleaned_response
        
    except Exception as e:
        logger.error(f"❌ Error generating response: {e}")
        logger.error(traceback.format_exc())
        
        # Provide sentiment-aware error message
        if sentiment == "frustrated":
            return "I sincerely apologize for the technical difficulty. I understand this is frustrating. Please try asking your question again, and I'll do my best to help you."
        else:
            return "I apologize, but I encountered a technical issue. Please try rephrasing your question, and I'll be happy to help."

