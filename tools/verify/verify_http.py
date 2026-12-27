"""Integration checks against the running Wiki, without starting another server."""
import os
import json
import asyncio
from wiki_mcp import TOOLS
from mcp.client.streamable_http import streamable_http_client
from mcp import ClientSession
import httpx

BASE = 'http://127.0.0.1:20812'
cases = {
    'item_lookup':dict(query='ra:item:6008'),
    'pokemon_search':dict(group='mobs',query='31159'),
    'dlc_search':dict(query='0308',view='guides'),
    'recipe':dict(item_id=7136),
    'find_npc':dict(name='Tool Dealer',map_name='alb2trea'),
    'npc_actions':dict(npc_id=1709),
    'item_sources':dict(item_id=501,map_name='alb2trea'),
    'transfers':dict(map_name='prontera',destination='prt_in'),
    'guide_search':dict(keywords='Faceworm_Nest',limit=1),
    'quest_steps':dict(quest_id=7129),
    'iro_instance':dict(page='Airship_Crash'),
    'iro_table':dict(page='Element',table=1,row='Water'),
    'iro_skill_quest':dict(page='Knight_Skill_Quest'),
    'growth_guide':dict(topic='rebirth'),
    'reward_details':dict(kind='group_db',item_id=603,role='box')
}


async def check():
    token=os.getenv('WIKI_HTTP_TOKEN')
    headers={'Authorization':'Bearer '+token} if token else {}
    async with httpx.AsyncClient(base_url=BASE,headers=headers,trust_env=False) as http:
        assert (await http.get('/health')).json()['records']>0
        names=set((await http.get('/api/v1/tools')).json())
        assert names==set(cases)=={f.__name__ for f in TOOLS}
        async with streamable_http_client(BASE+'/mcp',http_client=http) as (reader,writer,_):
            async with ClientSession(reader,writer) as session:
                await session.initialize()
                assert {tool.name for tool in (await session.list_tools()).tools}==names
                for name,args in cases.items():
                    response=await http.get('/api/v1/'+name,params=args)
                    result=await session.call_tool(name,args)
                    assert not result.isError and response.status_code==200,name
                    actual=[json.loads(part.text) for part in result.content]
                    expected=response.json()
                    if name=='item_lookup':
                        assert any(d['requires_active_quest']==21008 and d['mob']=='2401'
                                   for d in expected['quest_drops']), 'stale wiki service'
                    assert expected==(actual if isinstance(expected,list) else actual[0]),name
        for path,code in [('sql',404),('recipe',400),('recipe?item_id=bad',400),
                          ('recipe?item_id=1&item_id=2',400),('recipe?item_id=1&unexpected=2',400)]:
            assert (await http.get('/api/v1/'+path)).status_code==code
        assert (await http.post('/api/v1/recipe')).status_code==405
        assert (await http.get('/health',headers={'Origin':'https://example.org'})).status_code==403
        assert (await http.get('/health',headers={'Host':'example.org'})).status_code==400
        print(f'REST and Streamable HTTP agree on all {len(names)} tools. Request guards passed.')


if __name__=='__main__':
    asyncio.run(check())
