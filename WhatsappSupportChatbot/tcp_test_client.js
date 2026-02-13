const net = require('net');

const PORT = 5050;
const client = net.createConnection({ port: PORT }, () => {
    console.log('Connected to TCP test server');
    setInterval(() => {
        const msg = 'Hello from Node.js at ' + new Date().toISOString();
        client.write(msg + '\n');
        console.log('Sent:', msg);
    }, 3000);
});

client.on('data', (data) => {
    console.log('Received from server:', data.toString().trim());
});

client.on('end', () => {
    console.log('Disconnected from server');
});

client.on('error', (err) => {
    console.error('TCP client error:', err.message);
});
