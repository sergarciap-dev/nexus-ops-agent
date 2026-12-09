import asyncio
import sys
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from sqlalchemy import select, text
from app.core.config import settings
from app.db.models import Base, PolicyDocument
from app.db.session import AsyncSessionLocal, engine

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

POLICIES = [
    {
        "title": "Política de Reembolsos y Devoluciones B2B",
        "content": "Los clientes con tier 'enterprise' tienen hasta 30 días calendario desde la compra para solicitar reembolso total en licencias de software y servidores dedicados, siempre que no exista consumo excesivo de ancho de banda. Los clientes con tier 'standard' tienen 14 días calendario para hardware y 7 días para licencias activadas. Todo reembolso requiere aprobación de un supervisor humano."
    },
    {
        "title": "Acuerdos de Nivel de Servicio (SLA) y Soporte Técnico",
        "content": "Los clientes 'enterprise' cuentan con soporte 24/7 y tiempo máximo de primera respuesta de 1 hora para incidentes críticos. Los clientes 'standard' tienen cobertura en horario hábil (Lunes a Viernes de 09:00 a 18:00 CLT) con tiempo de respuesta de hasta 8 horas hábiles."
    },
    {
        "title": "Política de Garantía y Reemplazo de Hardware POS",
        "content": "Los terminales POS biométricos y equipamiento físico incluyen garantía de 12 meses por fallas de fábrica. Si el equipo presenta fallas dentro de los primeros 15 días de entrega, se gestiona reemplazo inmediato sin costo mediante ticket de soporte."
    }
]


async def seed_policies():
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await conn.run_sync(Base.metadata.create_all)

    embeddings_model = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001",
        google_api_key=settings.GOOGLE_API_KEY,
        output_dimensionality=768,
    )

    async with AsyncSessionLocal() as session:
        existing = await session.execute(select(PolicyDocument).limit(1))
        if existing.scalar_one_or_none():
            print("Las políticas vectoriales ya están cargadas en pgvector.")
            return

        for item in POLICIES:
            vector = await embeddings_model.aembed_query(f"{item['title']}: {item['content']}")
            doc = PolicyDocument(title=item["title"], content=item["content"], embedding=vector)
            session.add(doc)

        await session.commit()
        print("Políticas B2B vectorizadas e insertadas en pgvector correctamente.")


if __name__ == "__main__":
    asyncio.run(seed_policies())
