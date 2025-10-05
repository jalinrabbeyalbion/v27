"""
Entry point for running the Albion Online Discord Bot.
"""

if __name__ == "__main__":
    from src.main import main
    import asyncio
    
    asyncio.run(main())
