import asyncio
import os

LISTEN_PORT = int(os.environ.get("TCP_LISTEN_PORT", "8443"))
BACKEND_PORT = int(os.environ.get("TCP_BACKEND_PORT", "8444"))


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
    buf = b""
    try:
        while len(buf) < 64 and b"\r\n" not in buf:
            chunk = await asyncio.wait_for(reader.read(512), timeout=8)
            if not chunk:
                break
            buf += chunk
            if len(buf) >= 6 and not buf.startswith(b"PROXY "):
                break
            if len(buf) < 6 and not b"PROXY ".startswith(buf):
                break
    except Exception:
        pass

    if not buf:
        try:
            writer.close()
        except Exception:
            pass
        return

    payload = buf
    if buf.startswith(b"PROXY "):
        idx = buf.find(b"\r\n")
        payload = buf[idx + 2:] if idx >= 0 else b""

    try:
        br, bw = await asyncio.open_connection("127.0.0.1", BACKEND_PORT)
    except Exception:
        try:
            writer.close()
        except Exception:
            pass
        return

    if payload:
        bw.write(payload)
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
