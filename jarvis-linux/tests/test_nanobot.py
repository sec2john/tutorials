import asyncio
from nanobot import Nanobot


async def main():
    print("[JARVIS] Iniciando Nanobot con Ollama local...")

    async with Nanobot.from_config(
        model_preset="jarvis-local"
    ) as bot:

        print("[JARVIS] Enviando petición de prueba...")

        result = await bot.run(
            "Responde únicamente: Jarvis local operativo.",
            session_key="jarvis:test-local",
            channel="cli",
            chat_id="direct",
            sender_id="user",
            ephemeral=True,
        )

        print("\n[JARVIS] Respuesta:")
        print(result.content)

        print("\n[JARVIS] Estado:")
        print("Stop reason:", result.stop_reason)
        print("Error:", result.error)


if __name__ == "__main__":
    asyncio.run(main())
