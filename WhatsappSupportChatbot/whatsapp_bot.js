const { Client, LocalAuth } = require('whatsapp-web.js');
const qrcode = require('qrcode-terminal');
const fs = require('fs');
const path = require('path');
const net = require('net');

// Keep process alive on uncaught errors – log and continue so bot doesn't "log out" from one thrown error
process.on('unhandledRejection', (reason, promise) => {
    console.error('⚠️ Unhandled rejection (bot stays up):', reason);
});
process.on('uncaughtException', (err) => {
    console.error('⚠️ Uncaught exception (bot stays up):', err.message);
});

const downloadDir = path.join(__dirname, 'audios');
const imageDir = path.join(__dirname, 'images');
if (!fs.existsSync(downloadDir)) fs.mkdirSync(downloadDir);
if (!fs.existsSync(imageDir)) fs.mkdirSync(imageDir);

const client = new Client({
    authStrategy: new LocalAuth(),
    puppeteer: { 
        headless: false,
        args: [
            '--no-sandbox', 
            '--disable-setuid-sandbox'
        ],
        ignoreHTTPSErrors: true
    },
    webVersionCache: { type: 'none' }
});

let socketClient;
const SOCKET_PORT = 5050;

// Newline-delimited framing: accumulate data and split by '\n' so we never parse partial JSON
let socketBuffer = '';
// Serialize sending replies: process one at a time to avoid overloading the WhatsApp client
const responseLineQueue = [];
let responseQueueProcessing = false;

async function processOneResponseLine(line) {
    const trimmed = line.trim();
    if (!trimmed) return;
    try {
        const responseData = JSON.parse(trimmed);
        const { chatId, response } = responseData;

        if (!chatId || !response) {
            console.error('Invalid response data:', responseData);
            return;
        }

        const chat = await client.getChatById(chatId);
        if (chat) {
            const delay = Math.floor(Math.random() * 2000) + 1000;
            await new Promise(resolve => setTimeout(resolve, delay));
            await chat.sendMessage(response);
            console.log('✅ MESSAGE SENT:', response);
        } else {
            console.error('Chat not found:', chatId);
        }
    } catch (error) {
        console.error('Error processing response line:', error.message);
    }
}

async function processResponseQueue() {
    if (responseQueueProcessing || responseLineQueue.length === 0) return;
    responseQueueProcessing = true;
    while (responseLineQueue.length > 0) {
        const line = responseLineQueue.shift();
        await processOneResponseLine(line);
    }
    responseQueueProcessing = false;
    if (responseLineQueue.length > 0) processResponseQueue();
}

function connectToPython() {
    if (socketClient) socketClient.end();
    socketBuffer = '';

    socketClient = net.createConnection({ port: SOCKET_PORT }, () => {
        console.log('✅ Connected to Python server on port', SOCKET_PORT);
    });

    socketClient.on('error', (err) => {
        console.error('Socket error:', err.message);
        setTimeout(connectToPython, 2000);
    });

    socketClient.on('connect', () => {
        console.log('Successfully connected to Python server');
    });

    socketClient.on('end', () => {
        console.log('Disconnected from Python server');
        setTimeout(connectToPython, 2000);
    });

    socketClient.on('data', (data) => {
        socketBuffer += data.toString();
        const lines = socketBuffer.split('\n');
        socketBuffer = lines.pop() || '';
        for (const line of lines) {
            responseLineQueue.push(line);
        }
        processResponseQueue();
    });
}

function cleanupOldFiles(directory, maxAgeInMs) {
    fs.readdir(directory, (err, files) => {
        if (err) return;
        files.forEach(file => {
            const filePath = path.join(directory, file);
            fs.stat(filePath, (err, stats) => {
                if (err) return;
                if (Date.now() - stats.mtimeMs > maxAgeInMs) {
                    fs.unlink(filePath, () => {});
                }
            });
        });
    });
}

client.on('qr', (qr) => {
    console.log('\n📱 SCAN QR CODE:\n');
    qrcode.generate(qr, { small: true });
});

client.on('ready', () => {
    console.log('CLIENT IS READY!');
    console.log('whatsapp ready'); // ← FIXES TIMEOUT!
    console.log('WhatsApp Web connected');
    connectToPython();
    // Reconnect only on socket 'error' or 'end' – do not replace socket on a timer (was causing connect/disconnect loops)

    setInterval(() => {
        cleanupOldFiles(downloadDir, 15 * 60 * 1000);
        cleanupOldFiles(imageDir, 15 * 60 * 1000);
    }, 60 * 1000);

    setInterval(() => {
        if (socketClient?.writable && !socketClient.destroyed) {
            socketClient.write(JSON.stringify({ type: 'heartbeat', timestamp: Date.now() }) + '\n');
        }
    }, 10000);
});

client.on('message', async (msg) => {
    try {
        if (msg.fromMe) return;

        const chat = await msg.getChat();
        const sender = chat.name || chat.id._serialized;
        
        console.log('\n📨 NEW MESSAGE FROM:', sender);
        console.log('Content:', msg.body || 'Media');

        let audioFile = null, imageFile = null;
        if (msg.hasMedia) {
            const media = await msg.downloadMedia();
            if (media) {
                if (msg.type === 'ptt' || msg.type === 'audio') {
                    const ext = media.mimetype.split('/')[1] === 'ogg' ? 'ogg' : 'mp3';
                    const fileName = `${msg.id.id}.${ext}`;
                    audioFile = path.join(downloadDir, fileName);
                    fs.writeFileSync(audioFile, Buffer.from(media.data, 'base64'));
                    console.log('🎵 Audio saved:', fileName);
                } else if (msg.type === 'image') {
                    const fileName = `${msg.id.id}.png`;
                    imageFile = path.join(imageDir, fileName);
                    fs.writeFileSync(imageFile, Buffer.from(media.data, 'base64'));
                    console.log('🖼️ Image saved:', fileName);
                }
            }
        }

        // GET LATEST MESSAGE BY LATEST SENDER (1 message only)
        let latestMessage = null;
        try {
            const messages = await chat.fetchMessages({ limit: 1 });
            if (messages.length > 0) {
                const latestMsg = messages[0];
                if (!latestMsg.fromMe && latestMsg.id.id !== msg.id.id) {
                    latestMessage = {
                        sender: (await latestMsg.getContact())?.name || latestMsg.from.split('@')[0],
                        message: latestMsg.body || '',
                        type: latestMsg.type,
                        timestamp: latestMsg.timestamp
                    };
                    console.log('🔍 Latest from:', latestMessage.sender, '-', latestMessage.message || 'Media');
                }
            }
        } catch (error) {
            console.log('⚠️ No latest message');
        }

        const messageData = {
            sender,
            message: msg.body || '',
            chatId: chat.id._serialized,
            audioFile,
            imageFile,
            latestMessage, // Single latest message
            phone_number: chat.id._serialized.split('@')[0]
        };

        if (!socketClient || socketClient.destroyed) {
            console.error('❌ No socket - reconnecting...');
            connectToPython();
            return;
        }

        const messageString = JSON.stringify(messageData) + '\n';
        socketClient.write(messageString, (err) => {
            if (err) {
                console.error('❌ Write error:', err);
                connectToPython();
            } else {
                console.log('✅ SENT TO PYTHON');
            }
        });

    } catch (error) {
        console.error('❌ Error:', error.message);
    }
});

let isReinitializing = false;
client.on('disconnected', (reason) => {
    console.log('🔌 WhatsApp disconnected:', reason);
    if (isReinitializing) return;
    isReinitializing = true;
    console.log('Reinitializing in 3s – scan QR again if needed...');
    setTimeout(() => {
        client.initialize()
            .then(() => {
                console.log('✅ Reconnected to WhatsApp');
                isReinitializing = false;
            })
            .catch(err => {
                console.error('Reinit failed:', err.message);
                isReinitializing = false;
                console.log('Retry reconnecting in 10s...');
                setTimeout(() => { client.initialize().catch(() => {}); }, 10000);
            });
    }, 3000);
});

console.log('🚀 Starting WhatsApp Bot...\n');
client.initialize()
    .then(() => console.log('✅ Initialization complete!'))
    .catch(err => {
        console.error('💥 Init error:', err.message);
        process.exit(1);
    });