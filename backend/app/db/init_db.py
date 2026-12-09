import asyncio
import sys
from sqlalchemy import select
from app.db.models import Base, Customer, Order
from app.db.session import AsyncSessionLocal, engine

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())


async def init_and_seed():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Customer).limit(1))
        if result.scalar_one_or_none():
            print("La base de datos ya contiene datos iniciales.")
            return

        c1 = Customer(name="TechCorp SpA", email="soporte@techcorp.cl", tier="enterprise")
        c2 = Customer(name="InnovaRetail Ltda", email="compras@innovaretail.cl", tier="standard")
        session.add_all([c1, c2])
        await session.flush()

        orders = [
            Order(order_code="ORD-1001", customer_id=c1.id, product_name="Servidor Dedicado Cloud X1", amount=1250.0, status="delivered"),
            Order(order_code="ORD-1002", customer_id=c1.id, product_name="Licencia Firewall Enterprise (Anual)", amount=450.0, status="shipped"),
            Order(order_code="ORD-2001", customer_id=c2.id, product_name="Terminal POS Biométrico", amount=180.0, status="processing"),
        ]
        session.add_all(orders)
        await session.commit()
        print("Tablas creadas y datos de prueba insertados correctamente.")


if __name__ == "__main__":
    asyncio.run(init_and_seed())
