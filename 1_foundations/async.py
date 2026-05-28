from cgi import test
from pickle import TRUE
import asyncio

async def test_function() -> None:
    while True:
        print("Hello")
        await asyncio.sleep(1)

async def calling_function():
    while True:
        print("I'm also running !")
        await asyncio.sleep(2)

async def main() -> None:
    await asyncio.gather(test_function(), calling_function())

if __name__ == "__main__":
    # result = asyncio.run(test_function())
    asyncio.run(main())
    print("I am not waiting")