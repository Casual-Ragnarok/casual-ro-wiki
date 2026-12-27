import asyncio,sys,json
from pathlib import Path
import wiki_mcp
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
async def run():
    params=StdioServerParameters(command=sys.executable,args=['-X','utf8',str(Path(__file__).resolve().parents[2]/'wiki_mcp.py')])
    async with stdio_client(params) as (reader,writer):
        async with ClientSession(reader,writer) as client:
            await client.initialize()
            tools=(await client.list_tools()).tools
            assert len(tools)==14 and all(t.annotations.readOnlyHint for t in tools)
            for name,args,expected in [
                ('dlc_search',dict(query='0209-0042',view='modules'),'战神之塔'),
                ('dlc_search',dict(query='0308'),'世界隐藏任务'),
                ('dlc_search',dict(query='如来神掌',view='guides'),'prt_fild05'),
                ('dlc_search',dict(query='三十二溯月',view='guides'),'DivineSealTrial'),
                ('dlc_search',dict(query='0208',view='scripts',map_name='prontera'),'prontera'),
                ('item_lookup',dict(query='ra:map:普隆德拉'),'prontera'),
                ('find_npc',dict(name='卡普拉',map_name='普隆德拉'),'prontera'),
                ('transfers',dict(map_name='普隆德拉'),'prontera'),
                ('reward_details',dict(kind='group_db',item_id=603,role='box'),'BLUEBOX'),
                ('reward_details',dict(kind='packages',item_id=101471),'Fire_Bottle'),
                ('reward_details',dict(kind='reform',item_id=500024,role='result'),'Thanos_Sword'),
                ('reward_details',dict(kind='enchant',item_id=450177),'MinimumRefine'),
                ('reward_details',dict(kind='enchant_results',key='1'),'Wolf_Orb'),
                ('reward_details',dict(kind='randomopt_group',key='Group_1'),'VAR_STRAMOUNT'),
                ('item_lookup',dict(query='ra:skill:147'),'Roberto'),
                ('item_lookup',dict(query='ra:skill:1018'),'Mischna'),
                ('item_lookup',dict(query='ra:skill:SM_MOVINGRECOVERY'),'izlude_in'),
                ('item_lookup',dict(query='ra:skill:TF_SPRINKLESAND'),'Bag Seller'),
                ('item_lookup',dict(query='ra:skill:MC_CARTREVOLUTION'),'random_one_of'),
                ('item_lookup',dict(query='ra:item:952'),'TF_SPRINKLESAND'),
                ('guide_search',dict(keywords='Faceworm_Nest',limit=1),'reference_coordinates'),
                ('iro_instance',dict(page='Airship_Crash'),'development'),
                ('iro_instance',dict(page='Infinity_Space'),'cmd_fild07'),
                ('iro_instance',dict(page='Faceworm_Nest'),'dali'),
                ('iro_skill_quest',dict(page='Knight_Skill_Quest'),'prontera'),
                ('item_lookup',dict(query='ra:skill:AM_BIOETHICS'),'Vaporize'),
                ('item_lookup',dict(query='ra:skill:SA_ELEMENTFIRE'),'990'),
                ('item_lookup',dict(query='ra:skill:CR_SHRINK'),'gef_fild13'),
                ('item_lookup',dict(query='ra:skill:KN_CHARGEATK'),'Knight_Skill_Quest'),
                ('growth_guide',dict(topic='rebirth'),'yuno_in05'),
                ('growth_guide',dict(topic='eden',level=12),'CONDOR'),
                ('growth_guide',dict(topic='weapons',job='Hunter'),'18106'),
                ('growth_guide',dict(topic='jobs',job='rune_knight'),'prt_in'),
                ('quest_steps',dict(quest_id=7129),'CONDOR'),
                ('growth_guide',dict(topic='career',job='knight'),'LordKnight'),
                ('iro_table',dict(page='Element',table=1,row='Water'),'Neutral'),
                ('iro_table',dict(page='Base_EXP_Chart',table=7,row='260'),'Fourth Class'),
                ('iro_table',dict(page='Experience'),'Party Sharing'),
                ('iro_table',dict(page='Job_EXP_Chart'),'Summoner'),
                ('find_npc',dict(name='卡普拉',map_name='alb2trea'),'Kafra Employee'),
                ('find_npc',dict(name='Tool Dealer',map_name='alb2trea'),'Tool Dealer#alb'),
                ('npc_actions',dict(npc_id=1709),'stock'),
                ('item_sources',dict(item_id=612,map_name='geffen_in'),'购买锻造用品'),
                ('item_sources',dict(item_id=612,map_name='ein_in01'),'Paul Spanner'),
                ('item_sources',dict(item_id=501,map_name='alb2trea'),'Tool Dealer#alb'),
                ('quest_steps',dict(quest_id=21001),'iz_int'),
                ('transfers',dict(map_name='prontera',destination='prt_in'),'240,139'),
                ('recipe',dict(item_id=7136),'7129'),
                ('guide_search',dict(keywords='本服装死',limit=1),'15001'),
                ('guide_search',dict(keywords='本服急救',limit=1),'59,43'),
                ('guide_search',dict(keywords='骑乘术',limit=1),'骑士租大嘴鸟'),
                ('guide_search',dict(keywords='npc/merchants/renters.txt prontera 55,350',limit=1),'2,500'),
                ('guide_search',dict(keywords='本服租车',limit=1),'151,29'),
                ('guide_search',dict(keywords='超级初心者租车',limit=1),'1,900'),
                ('guide_search',dict(keywords='本服猎鹰',limit=1),'381,304'),
                ('guide_search',dict(keywords='伊甸园高级装备',limit=1,step=5),'154,13'),
                ('guide_search',dict(keywords='国际服伊甸园装备任务',limit=1,step=8),'155,13'),
                ('guide_search',dict(keywords='本服帝国圣卫军转职',limit=1),'179,28'),
                ('guide_search',dict(keywords='国际服帝国圣卫军转职',limit=1),'181,10'),
                ('guide_search',dict(keywords='原文 Potent Mana Stone',limit=1),'Potent Mana Stone'),
                ('guide_search',dict(keywords='国际服十字军转职',limit=1,step=2),'#1041'),
                ('guide_search',dict(keywords='图文 牧师',limit=1,step=2),'汤玛斯'),
                ('guide_search',dict(keywords='图文 沿围栏调查',limit=1),'第3页 图注'),
                ('guide_search',dict(keywords='图文 pdf.629edd0c860ee22e',limit=1,step=2),'汤玛斯'),
                ('guide_search',dict(keywords='进阶二转',limit=1),'继续阅读'),
                ('guide_search',dict(keywords='神枪手转职',limit=1,step=3),'#1013'),
                ('guide_search',dict(keywords='正文 游侠转职',limit=1),'机译参考'),
                ('guide_search',dict(keywords='原文 Crusader Job Change Guide',limit=1,step=26),'440'),
                ('guide_search',dict(keywords='强酸瓶'),'盐酸瓶'),
                ('item_lookup',dict(query='ra:item:100951'),'CachuaCoupon01'),
                ('item_lookup',dict(query='ra:item:580008'),'Refine'),
                ('item_lookup',dict(query='ra:item:713'),'Iron_Arrow'),
                ('item_lookup',dict(query='ra:item:450033'),'shop_ext161_'),
                ('item_lookup',dict(query='ra:item:470023'),'Yeoncheong'),
                ('item_lookup',dict(query='ra:item:100194'),'alb2trea'),
                ('item_lookup',dict(query='ra:item:1750',offset=10),'Source'),
                ('item_lookup',dict(query='ra:item:929'),'Immortal Heart')]:
                result=await client.call_tool(name,args)
                assert not result.isError and expected in str(result.content),(name,str(result.content)[:300])
                print(name,'OK')
if __name__=='__main__':asyncio.run(run())
