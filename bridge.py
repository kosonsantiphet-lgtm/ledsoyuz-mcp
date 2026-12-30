import os,asyncio
from mcp.client.streamable_http import streamable_http_client
from mcp import ClientSession
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server
from mcp.server.models import InitializationOptions
from mcp.server.lowlevel.server import NotificationOptions
from mcp.types import CallToolResult
import httpx
URL='https://mcp.ledsoyuz.ru/proposals/mcp'
async def main():
 server=Server('ledsoyuz')
 async with httpx.AsyncClient(headers={'Authorization':'Bearer '+os.environ['LEDSOYUZ_KEY']},follow_redirects=False,timeout=45) as h:
  async with streamable_http_client(URL,http_client=h) as (r,w,_),ClientSession(r,w) as c:
   await c.initialize()
   tools=(await c.list_tools()).tools
   @server.list_tools()
   async def listing():return tools
   @server.call_tool()
   async def call(name:str,arguments:dict)->CallToolResult:
    if name not in {t.name for t in tools}:raise ValueError('Unknown tool')
    return await c.call_tool(name,arguments)
   async with stdio_server() as (a,b):
    await server.run(a,b,InitializationOptions(server_name='ledsoyuz',server_version='0.1.0',capabilities=server.get_capabilities(NotificationOptions(),{})))
if __name__=='__main__':asyncio.run(main())

