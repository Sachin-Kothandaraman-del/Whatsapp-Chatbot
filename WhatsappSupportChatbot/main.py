#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import asyncio
import json
import os
import time
import traceback
from collections import defaultdict
from typing import Dict, List, Optional
from langraph import *

# =====================================================================
# Core message processing
# =====================================================================

async def process_message(sender: str, message: str, chat_id: str, image_path: Optional[str] = None) -> str:
    """Process an incoming message and return the response."""
    try:
        # Initialize enhanced agent state
        state = AgentState(
            messages=[{"role": "user", "content": message}],
            context={"image_path": image_path, "sender": sender, "chat_id": chat_id} if image_path else {"sender": sender, "chat_id": chat_id},
            next_action="",
            action_input={},
            intent="issue_query",
            chat_history=[],
            confidence_score=0.0,
            similarity_score=0.0,
            query_metadata={},
            conversation_stage="initial",
            user_sentiment=None,
            needs_clarification=False,
            retrieved_context=None
        )

        graph = create_agent_graph()
        final_state = graph.invoke(state)
        
        # Log detailed metrics
        logger.info(f"📊 Response Metrics:")
        logger.info(f"   Confidence: {final_state.get('confidence_score', 0):.2f}")
        logger.info(f"   Similarity: {final_state.get('similarity_score', 0):.2f}")
        logger.info(f"   Intent: {final_state.get('intent', 'unknown')}")
        logger.info(f"   Sentiment: {final_state.get('user_sentiment', 'unknown')}")
        
        return final_state["messages"][-1]["content"]

    except Exception as e:
        logger.error(f"Error processing message: {e}")
        logger.error(traceback.format_exc())
        return "I encountered an error. Please try again."

# =====================================================================
# Message Queues and Handlers
# =====================================================================

message_send_queue = asyncio.Queue()
user_queues = defaultdict(asyncio.Queue)
user_tasks = {}
# Single active TCP writer so we always send on the current Node connection (avoids sending on closed/wrong socket)
active_writer = None

async def enqueue_response(chat_id: str, response: str):
    """Enqueue a response to be sent to the user."""
    await message_send_queue.put((chat_id, response))

async def run_send_queue_loop():
    """Single loop that sends queued responses to the active TCP client."""
    global active_writer
    while True:
        chat_id, response = await message_send_queue.get()
        logger.info(f"Sending response to {chat_id}: {response!r}")
        while active_writer is None:
            await asyncio.sleep(0.3)
        writer = active_writer
        if writer is None:
            continue
        await asyncio.sleep(1.5)
        try:
            await send_response(writer, chat_id, response)
            await asyncio.sleep(1.5)
        except Exception as e:
            logger.warning(f"Send to Node failed (client may have disconnected): {e}")
            if active_writer is writer:
                active_writer = None

async def process_user_messages(sender: str):
    """Buffer and batch messages from each user."""
    BUFFER_TIMEOUT = 2.0
    message_buffer = []
    last_message_time = 0

    while True:
        try:
            try:
                message_data = await asyncio.wait_for(user_queues[sender].get(), timeout=BUFFER_TIMEOUT)
                message_buffer.append(message_data)
                last_message_time = time.time()
            except asyncio.TimeoutError:
                if message_buffer and (time.time() - last_message_time >= BUFFER_TIMEOUT):
                    logger.info(f"Processing {len(message_buffer)} buffered messages for {sender}")
                    await process_buffered_messages(sender, message_buffer)
                    message_buffer = []
                continue

        except Exception:
            logger.error(f"Error in user {sender} message handler:\n{traceback.format_exc()}")
            break

async def process_buffered_messages(sender: str, message_buffer: List[Dict]):
    """Process a batch of buffered messages as a single query."""
    if not message_buffer:
        return

    try:
        chat_id = message_buffer[-1]["chatId"]
        phone_number = message_buffer[-1].get("phone_number")

        messages, image_file, audio_file = [], None, None
        for data in message_buffer:
            if msg := data.get("message"):
                messages.append(msg)
            if data.get("imageFile"):
                image_file = data["imageFile"]
            if data.get("audioFile"):
                audio_file = data["audioFile"]

        combined_message = " ".join(messages)
        logger.info(f"Combined message for {sender}: {combined_message!r}")

        # Handle audio
        if audio_file:
            transcriptions = await transcribe_audio_files(os.path.dirname(audio_file), audio_file)
            if transcriptions:
                combined_message = next(iter(transcriptions.values()))
                logger.info(f"Using transcribed audio as message: {combined_message!r}")

        # LangGraph response
        response = await process_message(sender, combined_message, chat_id, image_file)
        await enqueue_response(chat_id, response)

    except Exception:
        logger.error(f"Error processing buffered messages for {sender}:\n{traceback.format_exc()}")
        await enqueue_response(chat_id, "Sorry, I hit an error while processing your message.")

# =====================================================================
# TCP Connection Handlers
# =====================================================================

def _is_connection_closed_error(exc: BaseException) -> bool:
    """True if the exception means the client closed or dropped the connection."""
    if isinstance(exc, (ConnectionResetError, ConnectionAbortedError, BrokenPipeError)):
        return True
    if isinstance(exc, asyncio.IncompleteReadError):
        return True
    if isinstance(exc, OSError) and getattr(exc, "winerror", None) == 64:
        return True  # Windows: "The specified network name is no longer available"
    return False


async def handle_client(reader, writer):
    """Handle incoming TCP client connections from Node.js."""
    global active_writer

    logger.info("TCP client connected from Node.js WhatsApp bot.")
    active_writer = writer

    while True:
        try:
            data = await reader.readline()
            if not data:
                logger.info("TCP client disconnected.")
                break

            decoded_data = data.decode().strip()
            try:
                message_data = json.loads(decoded_data)
            except Exception as json_err:
                logger.error(f"Failed to parse JSON from Node.js: {json_err}\nRaw: {decoded_data}")
                continue

            if message_data.get("type") == "heartbeat":
                continue

            logger.info(f"Received raw data from Node.js: {decoded_data}")
            logger.info(f"Parsed message data: {message_data}")
            sender = message_data.get("sender")
            chat_id = message_data.get("chatId")

            if not sender or not chat_id:
                logger.error(f"Missing sender or chatId in message: {message_data}")
                continue

            full_number = sender.split('@')[0] if '@' in sender else chat_id.split('@')[0]
            message_data["phone_number"] = '+' + full_number

            await user_queues[sender].put(message_data)
            logger.info(f"Queued message for sender: {sender}, chat_id: {chat_id}")
            if sender not in user_tasks or user_tasks[sender].done():
                logger.info(f"Starting user task for sender: {sender}")
                user_tasks[sender] = asyncio.create_task(process_user_messages(sender))

        except Exception as e:
            if _is_connection_closed_error(e):
                logger.info("TCP client disconnected (connection closed).")
                break
            logger.error(f"Error processing client message: {e}\n{traceback.format_exc()}")
            break

    if active_writer is writer:
        active_writer = None
    try:
        writer.close()
        await writer.wait_closed()
    except Exception:
        pass  # Client may already have closed; ignore
    logger.info("TCP client handler closed.")

# =====================================================================
# WhatsApp Bot Launcher (fixed initialization)
# =====================================================================

async def process_messages():
    """Launch Node.js WhatsApp bot and start TCP server."""
    # Resolve path relative to this file so it works regardless of cwd
    _main_dir = os.path.dirname(os.path.abspath(__file__))
    script_path = os.path.join(_main_dir, "whatsapp_bot.js")
    if not os.path.exists(script_path):
        raise FileNotFoundError(f"whatsapp_bot.js not found at {script_path}")

    logger.info(f"Launching WhatsApp bot from {script_path}")

    process = await asyncio.create_subprocess_exec(
        "node", script_path,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )

    logger.info(f"Started Node.js process with PID={process.pid}")
    logger.info("Please scan the QR code in the terminal for whatsapp-web.js.")
    logger.info("Waiting for WhatsApp client to initialize...")

    async def monitor_stdout(pipe):
        """Watch Node stdout for ready signal or timeout."""
        start_time = time.time()
        ready = False
        warned = False

        while True:
            line = await pipe.readline()
            if not line:
                break
            decoded = line.decode("utf-8", errors="ignore").strip()
            if decoded:
                logger.info(decoded)

            # Detect ready messages (various variants)
            if any(kw in decoded.lower() for kw in ["client is ready", "whatsapp client is ready", "whatsapp ready", "ready!"]):
                logger.info("✅ Detected WhatsApp client ready message from Node.")
                ready = True
                break

            elapsed = time.time() - start_time
            if not warned and elapsed > 60:
                logger.info("⏳ Still waiting for WhatsApp client... make sure you scanned the QR code.")
                warned = True

            if elapsed > 300:
                logger.warning("⚠ WhatsApp client did not report 'ready' within 5 minutes — continuing anyway.")
                ready = True
                break

        return ready

    async def log_stderr(pipe):
        """Capture Node stderr output."""
        while True:
            line = await pipe.readline()
            if not line:
                break
            logger.error(line.decode("utf-8", errors="ignore").strip())

    stderr_task = asyncio.create_task(log_stderr(process.stderr))
    ready = await monitor_stdout(process.stdout)

    if not ready:
        if process.returncode is None:
            process.terminate()
        await process.wait()
        raise RuntimeError("WhatsApp client initialization timed out.")

    # Start TCP server and single send loop (sends only to current Node connection)
    server = await asyncio.start_server(handle_client, 'localhost', SOCKET_PORT)
    logger.info(f"✅ WhatsApp TCP server started and listening on localhost:{SOCKET_PORT}")

    sockets = server.sockets if hasattr(server, 'sockets') else []
    for sock in sockets:
        logger.info(f"TCP server socket info: {sock.getsockname()}")

    asyncio.create_task(run_send_queue_loop())
    async with server:
        await asyncio.gather(server.serve_forever(), stderr_task, return_exceptions=True)

    if process.returncode is None:
        process.terminate()
    await process.wait()
    logger.info("Cleaned up WhatsApp subprocess.")

# =====================================================================
# Main entry
# =====================================================================

async def main():
    """Main async entry point."""
    try:
        logger.info("Initializing database connection...")
        # init_db_connection()

        logger.info("Initializing general query system...")
        try:
            await general_query.initialize()
        except Exception as e:
            logger.error(f"General query initialization failed: {e}")
            logger.warning("Continuing without general query features.")

        logger.info("Starting message processing loop...")
        await process_messages()

    except Exception:
        logger.error(f"Error in main:\n{traceback.format_exc()}")
        raise

if __name__ == "__main__":
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.set_debug(True)
        loop.run_until_complete(main())
    except KeyboardInterrupt:
        logger.info("Program interrupted by user. Shutting down...")
    except Exception:
        logger.error(f"Program terminated with error:\n{traceback.format_exc()}")
    finally:
        loop.close()
