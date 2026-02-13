import asyncio

PORT = 5050

async def handle_client(reader, writer):
    print('Client connected')
    while True:
        data = await reader.readline()
        if not data:
            break
        print('Received:', data.decode().strip())
        writer.write(b'ACK\n')
        await writer.drain()
    writer.close()
    await writer.wait_closed()
    print('Client disconnected')

async def main():
    server = await asyncio.start_server(handle_client, 'localhost', PORT)
    print(f'TCP test server listening on localhost:{PORT}')
    async with server:
        await server.serve_forever()

if __name__ == '__main__':
    asyncio.run(main())
