import asyncio
from httpx import AsyncClient, ASGITransport
from app.main import app

async def test():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        # Admin summary
        r = await c.get("/api/v1/admin/summary")
        d = r.json()
        print("Summary:", r.status_code)
        if d.get("success"):
            for k, v in d["data"].items():
                print(f"  {k}: {v}")

        # Audit log
        r2 = await c.get("/api/v1/admin/audit-log?page=1&page_size=3")
        d2 = r2.json()
        print(f"Audit log: {r2.status_code}, total={d2['data']['total']}")

        # General requests
        r3 = await c.get("/api/v1/admin/general-requests?page=1&page_size=3")
        d3 = r3.json()
        print(f"General requests: {r3.status_code}, total={d3['data']['total']}")

asyncio.run(test())
