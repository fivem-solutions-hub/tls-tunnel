import asyncio
import os

LISTEN_PORT = int(os.environ.get("PORT", "10000"))
BACKEND_PORT = int(os.environ.get("BACKEND_PORT", "10001"))


async def pipe(reader, writer):
    try:
        while True:
            chunk = await reader.read(65536)
            if not chunk:
                break
            writer.write(chunk)
            await writer.drain()
    except Exception:
        pass
    finally:
        try:
            writer.close()
        except Exception:
            pass


async def handle(reader, writer):
    try:
        head = await reader.readuntil(b"\r\n\r\n")
    except Exception:
        try:
            writer.close()
        except Exception:
            pass
        return

    first = head.split(b"\r\n", 1)[0]
    parts = first.split()
    path = parts[1].decode(errors="ignore") if len(parts) > 1 else "/"

    if path.split("?")[0] == "/health":
        writer.write(
            b"HTTP/1.1 200 OK\r\n"
            b"Content-Type: text/plain\r\n"
            b"Content-Length: 2\r\n"
            b"Connection: close\r\n\r\nok"
        )
        try:
            await writer.drain()
        except Exception:
            pass
        try:
            writer.close()
        except Exception:
            pass
        return

    try:
        br, bw = await asyncio.open_connection("127.0.0.1", BACKEND_PORT)
    except Exception:
        try:
            writer.close()
        except Exception:
            pass
        return

    bw.write(head)
    try:
        await bw.drain()
    except Exception:
        pass

    await asyncio.gather(pipe(reader, bw), pipe(br, writer))


async def main():
    server = await asyncio.start_server(handle, "0.0.0.0", LISTEN_PORT)
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())
