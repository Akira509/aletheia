import asyncio
from skernel.kernel import initialize_kernel

async def main():
    kernel = initialize_kernel()

    result = await kernel.invoke_prompt(
        "Explain the role of multi-agent systems in healthcare in 2 sentences."
    )

    print(result)

if __name__ == "__main__":
    asyncio.run(main())
