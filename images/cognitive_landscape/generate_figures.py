"""Generate the five vector diagrams for the cognitive-landscape chapter.
Requires Python 3 and Inkscape. Run from any working directory.
SVG originals and print-ready PDFs are written beside this file.
"""
from pathlib import Path
import html
import subprocess

OUT = Path(__file__).resolve().parent
FONT = "Noto Sans CJK SC, Microsoft YaHei, sans-serif"
INK = "#253e3a"
BLUE = "#2277a7"
TEAL = "#28766d"
GOLD = "#af6b29"
GREEN = "#547a4e"
PALE = "#edf4e9"

class Figure:
    def __init__(self, w, h, name):
        self.w, self.h, self.name = w, h, name
        self.p = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
            '<defs>' + ''.join(f'<marker id="arr-{n}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10Z" fill="{c}"/></marker>' for n,c in [('blue',BLUE),('gold',GOLD),('teal',TEAL),('ink',INK),('white','#ffffff')]) +
            '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#dbeef5"/><stop offset="1" stop-color="#f7fbfc"/></linearGradient><linearGradient id="hill" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#95af7a"/><stop offset="1" stop-color="#5d8159"/></linearGradient></defs>',
            f'<rect width="{w}" height="{h}" fill="#fffdf8" rx="14"/>'
        ]
    def rect(self,x,y,w,h,fill,stroke="none",r=12,sw=2):
        self.p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    def path(self,d,fill="none",stroke="none",sw=2,dash=None,arrow=None,opacity=1):
        ds=f' stroke-dasharray="{dash}"' if dash else ''
        ar=f' marker-end="url(#arr-{arrow})"' if arrow else ''
        self.p.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" opacity="{opacity}"{ds}{ar}/>')
    def circle(self,x,y,r,fill,stroke="none",sw=2):
        self.p.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    def txt(self,x,y,s,size=27,color=INK,bold=False,anchor="middle"):
        lines=s.split("\n")
        self.p.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{FONT}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">' + ''.join(f'<tspan x="{x}" dy="{0 if i==0 else size*1.32}">{html.escape(line)}</tspan>' for i,line in enumerate(lines))+'</text>')
    def tag(self,x,y,w,h,title,body,accent=INK,fill="#ffffff",ts=28,bs=22):
        self.rect(x,y,w,h,fill,accent,r=12,sw=1.5)
        self.txt(x+w/2,y+ts+9,title,ts,accent,True)
        if body:self.txt(x+w/2,y+ts+bs+20,body,bs,INK)
    def arrow(self,d,color="teal",sw=4,dash=None):
        self.path(d,stroke={"teal":TEAL,"blue":BLUE,"gold":GOLD,"ink":INK,"white":"#fff"}[color],sw=sw,dash=dash,arrow=color)
    def save(self):
        svg=OUT/f"{self.name}.svg"; pdf=OUT/f"{self.name}.pdf"
        svg.write_text("".join(self.p)+"</svg>",encoding="utf-8")
        subprocess.run(["inkscape",str(svg),"--export-text-to-path","--export-type=pdf",f"--export-filename={pdf}"],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        subprocess.run(["inkscape",str(svg),"--export-type=png","--export-width=1600",f"--export-filename={OUT}/{self.name}.png"],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)

def overview():
    f=Figure(1600,1080,"01_overview")
    f.rect(0,0,1600,1080,"url(#sky)",r=0)
    f.rect(26,23,1548,122,"#ffffff",r=20)
    f.txt(51,68,"工作记忆 h ｜ 大气与水汽",34,BLUE,True,"start")
    f.txt(51,111,"FWLT：输入区 I、草稿区 D、输出区 O；持续循环、按需表达",24,INK,False,"start")
    f.tag(1120,42,427,104,"SPC / AHC → TCE","JEPA 预测 → 低秩系数、温度",GOLD,ts=28,bs=20)
    # atmosphere: pressure field flowing in the air only
    for dy in (0,34,68):
        f.path(f"M75 {270+dy} C240 {185+dy} 410 {185+dy} 530 {245+dy}",stroke="#e2b586",sw=3)
    f.arrow("M100 234 C230 194 376 207 476 225","gold",4)
    f.arrow("M1118 150 L1118 174 Q1004 215 918 235","gold",4)
    f.txt(270,180,"气压：当轮有限方向调制",24,GOLD,True)
    # Clouds
    for d in [
        "M455 333 C395 333 390 270 444 257 C458 202 522 195 558 233 C600 203 661 219 672 264 C725 251 760 309 720 333 Z",
        "M1050 302 C1002 302 984 252 1027 233 C1044 183 1102 182 1133 220 C1174 203 1226 226 1219 270 C1260 278 1243 305 1200 305 Z"]:
        f.path(d,"#ffffff","#a1bac8",3)
    f.txt(571,284,"局部 CSO 凝结核",27,BLUE,True)
    f.txt(1134,264,"恢复后的活动结构",24,BLUE,True)
    # terrain profile and crust / lateral strata
    land="M0 616 L105 507 L225 365 L352 535 L465 430 L542 547 L630 450 L735 560 L840 609 L962 647 L1080 671 L1208 643 L1325 666 L1453 643 L1600 650"
    f.path(land+" L1600 985 L0 985 Z","#c5a184")
    f.path(land+" L1600 761 C1330 784 1160 750 960 779 C720 790 500 710 350 700 L0 737 Z","url(#hill)")
    f.path("M225 365 L352 535 L465 430 L542 547 L630 450 L735 560 L629 601 L530 579 L461 534 L358 600 L282 506 Z","#52794f",opacity=.80)
    f.path("M175 424 L225 365 L277 437 L254 421 L228 442 L204 418 Z","#f6f9f8")
    for shift in (0,47,94):
        f.path(f"M0 {768+shift} C250 {700+shift} 370 {865+shift} 560 {833+shift} S840 {738+shift} 1030 {820+shift} S1360 {780+shift} 1600 {819+shift}",stroke="#99765d",sw=3)
    # streams and lake
    f.path("M462 455 C476 519 548 546 626 564 S710 585 763 603 S850 637 984 659 S1080 676 1121 675",stroke="#cce8f3",sw=18)
    f.path("M462 455 C476 519 548 546 626 564 S710 585 763 603 S850 637 984 659 S1080 676 1121 675",stroke=BLUE,sw=10)
    f.path("M630 466 C655 520 654 541 626 564",stroke="#64b0d5",sw=8)
    f.arrow("M765 604 Q844 643 905 646","blue",5)
    f.path("M1094 675 C1158 628 1256 617 1358 648 C1456 679 1413 733 1293 741 C1198 745 1133 718 1094 675 Z","#4a9cc4",BLUE,3)
    f.path("M1087 675 L1163 660 L1139 703 Z","#e8cb7c")
    f.arrow("M1215 683 L1330 683","white",4)
    # rainfall & recall
    for x in (481,520,559,598,637,676):
        f.path(f"M{x} 344 l-11 25 M{x-18} 380 l-11 25",stroke=BLUE,sw=4)
    f.arrow("M565 343 L565 539","blue",6)
    f.tag(650,340,350,109,"降雨 h → E","有来源的事件粒子；竞争准入",BLUE,ts=27,bs=20)
    f.arrow("M1338 635 C1453 524 1378 379 1214 314","blue",5,"14 9")
    f.tag(1212,354,350,107,"蒸发式召回 E → h","条件恢复；不确定性标记",BLUE,ts=27,bs=20)
    # direct labels
    f.tag(40,532,365,118,"结构记忆 Θ：地貌","个体生成规律与技能",GREEN,ts=29,bs=23)
    f.tag(1152,524,390,111,"情景记忆 E：水系","有历史身份的经历与关系",BLUE,ts=28,bs=22)
    f.arrow("M892 654 L892 765","gold",6)
    f.tag(655,771,486,119,"侵蚀 / 沉积 E → Θ","跨经历核验、抽象、版本发布",GOLD,ts=29,bs=23)
    f.tag(39,763,380,119,"地貌塑造未来的流动","生成、恢复、选择的先验条件",GREEN,ts=27,bs=21)
    f.tag(1196,768,362,119,"水量与历史变化","衰减、压缩、淘汰；\n不是所有经历都会沉降",BLUE,ts=26,bs=20)
    # deep plate layer
    f.rect(0,951,1600,129,"#8a624c",r=0)
    f.path("M1150 951 L1174 1080",stroke="#ead2bc",sw=5)
    f.arrow("M70 1020 H318","white",5)
    f.arrow("M1530 1020 H1282","white",5)
    f.txt(800,1001,"板块运动：代际重构",30,"#fff",True)
    f.txt(800,1041,"公共内核版本迁移 ϑ⁽ᵍ⁾ → ϑ⁽ᵍ⁺¹⁾ ｜ 个体地貌须适配、验证与保留",24,"#fff")
    f.save()

def pressure():
    f=Figure(1600,850,"02_pressure")
    f.rect(35,34,1530,276,"#e4f0f5",r=22)
    f.txt(70,82,"即时气象：控制器只作用于运行计算",34,GOLD,True,"start")
    f.tag(65,115,290,126,"工作快照","SPC 状态、AHC 调制\n目标、资源、结构激活",TEAL,ts=27,bs=22)
    f.tag(460,115,315,126,"TCE / JEPA","预测短程表征变化\n生成头输出控制量",GOLD,ts=27,bs=22)
    f.tag(885,115,637,126,"当轮动态增量 ΔWⱼ","低秩系数 d、正温度 T、合法路由\n限幅、许可、按轮生成",GOLD,ts=28,bs=22)
    f.arrow("M355 177 H455","gold"); f.arrow("M775 177 H880","gold")
    f.rect(35,335,1530,479,"#edf1e4",r=22)
    f.txt(70,382,"地质稳定面：三类参数的有效作用不是一种写入",34,GREEN,True,"start")
    f.tag(75,435,390,155,"公共内核 Wᵇᵃˢᵉ","当代个体运行期冻结\n仅代际发布可变",GREEN,ts=28,bs=23)
    f.tag(603,435,390,155,"个体增量 ΔWΘ","已发布的结构版本 v\n根据条件激活，不即时修改",GREEN,ts=28,bs=23)
    f.tag(1135,435,390,155,"即时增量 ΔWⱼ","rⱼ ≪ min(p,q)\n本轮生效、随后重新生成",GOLD,ts=28,bs=23)
    f.arrow("M1200 243 V430","gold")
    f.path("M1042 388 L1042 620",stroke="#b47740",sw=3,dash="10 8")
    f.txt(1042,649,"写入隔离",23,GOLD,True)
    f.txt(533,528,"＋",44,TEAL,True)
    f.txt(1062,528,"＋",44,TEAL,True)
    for x in (270,798,1330):f.arrow(f"M{x} 590 V682","teal")
    f.tag(195,682,1210,106,"Wᵉᶠᶠ = Wᵇᵃˢᵉ + ΔWΘ + ΔWⱼ","改变风向而非改写山川：运行中的叠加 ≠ 长期知识学习",TEAL,ts=31,bs=24)
    f.save()

def rain():
    f=Figure(1600,845,"03_rain_recall")
    f.rect(30,25,1540,327,"#e6f0f5",r=20)
    f.txt(60,71,"大气：同一工作版本上的凝结与外部表达相互独立",31,BLUE,True,"start")
    f.tag(56,125,300,117,"工作版本 hₖ","局部 CSO 轨迹\n对象与关系变化",BLUE,ts=27,bs=21)
    f.tag(443,125,330,117,"事件凝结器","来源与身份绑定\n快慢积累、发射提议",BLUE,ts=27,bs=21)
    f.tag(861,125,330,117,"预算裁决","粒度、码长、额度\n重要事实保留通路",BLUE,ts=27,bs=21)
    f.tag(1267,125,275,117,"降雨载荷","有身份的粒子\n并非全文转存",BLUE,ts=27,bs=21)
    for a,b in [(356,443),(773,861),(1191,1267)]:f.arrow(f"M{a} 184 H{b-5}","blue")
    f.arrow("M210 242 V292 H400","teal")
    f.txt(416,298,"输出就绪时按需发射到现实；无外部输出也可以降雨",23,TEAL,True,"start")
    f.rect(30,380,1540,435,"#e7f2ed",r=20)
    f.txt(60,428,"水系：历史组织、选择性留存与条件恢复",31,TEAL,True,"start")
    f.arrow("M1405 242 V458","blue")
    f.tag(1212,465,330,135,"情景粒子 E","新建 / 续接历史\n独立年龄与有效期",TEAL,ts=28,bs=23)
    f.tag(800,465,330,135,"有界历史组织","竞争、协同、压缩\n历史身份与细节分别治理",TEAL,ts=28,bs=22)
    f.tag(387,465,330,135,"条件恢复","线索、证据引用\n标识缺测和推测",TEAL,ts=28,bs=23)
    f.tag(56,465,245,135,"回传准入","来源标记\n有限输入额度",TEAL,ts=27,bs=22)
    for a,b in [(1212,1130),(800,717),(387,301)]:f.arrow(f"M{a} 531 H{b+5}","teal")
    f.arrow("M178 465 V369 H45 V112 H150","blue",4,"12 9")
    f.tag(885,663,633,113,"留存与释放","有效性衰减不等于历史真值改变；释放不等于召回",GREEN,ts=28,bs=23)
    f.arrow("M965 600 V660","gold")
    f.tag(56,663,740,113,"慢回馈","恢复成功、沉降收益与失败证据反向校准凝结策略",GOLD,ts=28,bs=23)
    f.arrow("M552 600 V660","gold")
    f.save()

def erosion():
    f=Figure(1600,820,"04_erosion")
    f.txt(800,57,"同样的水流，长期反复才可能改变地貌",35,GREEN,True)
    for i,x in enumerate([32,550,1068]):
        f.rect(x,100,500,464,"#e6f0f3",r=16)
        lands=["M0 248 L110 123 L220 166 L285 226 L500 240",
               "M0 248 L110 123 L208 181 Q250 248 296 250 L500 240",
               "M0 248 L110 123 L193 183 Q238 282 305 255 L500 240"]
        # Local geology at each evolutionary stage.
        d=lands[i]
        # Use nested transform; figure's markup coordinate system is explicit.
        f.p.append(f'<g transform="translate({x},174)">')
        f.path(d+" L500 332 L0 332 Z","#bca083")
        f.path(d+" L500 278 L285 278 L210 251 L0 277 Z","#7d9a69")
        f.path(["M110 135 Q168 175 220 188 T315 240 H455",
                "M110 135 Q164 184 208 210 T296 251 L455 240",
                "M110 135 Q158 186 193 220 T305 255 L455 240"][i],stroke=BLUE,sw=9)
        if i>0:f.path("M319 254 L410 245 L440 255 L398 272 Z","#dfc17a")
        f.p.append('</g>')
        f.txt(x+250,146,["初始地貌 Θᵛ","多次独立反馈","发布新地貌 Θᵛ⁺¹"][i],29,GREEN,True)
        f.txt(x+250,535,["同一条件下的一条经历","反复侵蚀、沉积、也可能无变化","更少的未来认知成本"][i],23,INK)
    f.arrow("M535 300 H548","gold",3); f.arrow("M1053 300 H1066","gold",3)
    f.tag(50,609,480,162,"材料：情景证据","非重复来源、反证、适用条件\n按有效期组织，保留历史引用",BLUE,ts=29,bs=22)
    f.tag(561,609,480,162,"门控：学习事务","候选更新 → 独立验证\n收益、旧能力、风险、资源约束",GOLD,ts=29,bs=22)
    f.tag(1072,609,480,162,"发布：可回退版本","更新个体生成条件\n公共内核不因一次侵蚀而改写",GREEN,ts=29,bs=22)
    f.arrow("M530 691 H556","gold",3);f.arrow("M1041 691 H1067","gold",3)
    f.save()

def timescales():
    f=Figure(1600,900,"05_timescales")
    f.txt(55,65,"多频嵌套闭环：不同的变化拥有不同权限",34,INK,True,"start")
    f.txt(56,111,"横向表示相对时间跨度，不是固定秒数或地质年代。",24,INK,False,"start")
    f.arrow("M510 180 H1525","ink",4)
    f.txt(510,160,"快",24,INK,True)
    f.txt(1525,160,"慢",24,INK,True)
    rows=[
      ("即时认知与调制","气压 / 风 / 云",BLUE,530,880,"FWLT 循环、TCE 更新"),
      ("事件发射与恢复","降雨 / 蒸发",BLUE,550,1050,"工作—情景的异步交接"),
      ("情景留存与整理","河流 / 湖泊",TEAL,670,1190,"粒子演化、条件恢复、选择性遗忘"),
      ("个体结构学习","侵蚀 / 沉积",GREEN,810,1380,"Θ：慢更新、核验后版本发布"),
      ("族群与代际重构","板块运动",GOLD,1000,1510,"ϑ：代际训练、适配与迁移")
    ]
    for i,(title,sub,accent,start,end,tag) in enumerate(rows):
        y=215+i*113
        f.rect(39,y,1515,94,"#f3f5f1",r=12)
        f.txt(65,y+35,title,27,accent,True,"start")
        f.txt(65,y+68,sub,22,INK,False,"start")
        f.rect(start,y+22,end-start,49,accent,r=9)
        f.txt((start+end)/2,y+54,tag,21,"#fff",True)
    f.rect(39,802,1515,66,"#e2ede5",r=12)
    f.txt(797,843,"快环产生证据；慢环发布生成条件；长期反馈通过可检验的信用分配塑造快环。",25,TEAL,True)
    f.save()

def correspondence():
    f=Figure(1600,960,"06_correspondence")
    f.txt(55,68,"动力学同构性：比较的不是材料，而是演化算子与耦合关系",35,INK,True,"start")
    f.txt(55,112,"先约化地理与认知的状态，再检查流动、转移、反馈以及时间尺度是否保留。",25,INK,False,"start")
    f.rect(36,151,1528,252,"#e7eff5",r=18)
    f.txt(65,194,"地理系统 𝒢",30,BLUE,True,"start")
    f.tag(64,225,318,134,"大气状态 a","流动与气压梯度",BLUE,ts=27,bs=24)
    f.tag(454,225,318,134,"水文状态 w","降雨、汇流、储留",BLUE,ts=27,bs=24)
    f.tag(844,225,318,134,"地貌状态 m","侵蚀与沉积",GREEN,ts=27,bs=24)
    f.tag(1234,225,298,134,"地质状态 b","深层慢演化",GOLD,ts=27,bs=24)
    for a,b in [(382,454),(772,844)]:f.arrow(f"M{a} 290 H{b-5}","blue")
    f.arrow("M1162 290 H1229","blue",3,"7 6")
    f.rect(36,525,1528,252,"#e5efe8",r=18)
    f.txt(65,568,"AgentOS 系统 𝒜",30,TEAL,True,"start")
    f.tag(64,599,318,134,"工作记忆 h","FWLT + TCE",TEAL,ts=27,bs=24)
    f.tag(454,599,318,134,"情景记忆 E","凝结、留存与恢复",TEAL,ts=27,bs=24)
    f.tag(844,599,318,134,"个体结构 Θ","证据学习与发布",GREEN,ts=27,bs=24)
    f.tag(1234,599,298,134,"公共内核 ϑ","代际重构",GOLD,ts=27,bs=24)
    for a,b in [(382,454),(772,844)]:f.arrow(f"M{a} 664 H{b-5}","teal")
    f.arrow("M1162 664 H1229","teal",3,"7 6")
    for x in (223,613,1003,1383):
        f.arrow(f"M{x} 405 V516","gold",4,"10 8")
    f.rect(635,431,330,64,"#fffdf8",GOLD,r=10)
    f.txt(800,472,"约化状态映射 Φ",28,GOLD,True)
    f.arrow("M1003 225 V209 H223 V221","gold",3)
    f.arrow("M1383 359 V384 H1003 V363","gold",3)
    f.arrow("M613 359 V384 H223 V363","blue",3)
    f.arrow("M1003 599 V583 H223 V595","gold",3)
    f.arrow("M1383 733 V758 H1003 V737","gold",3)
    f.arrow("M613 733 V758 H223 V737","teal",3)
    f.rect(36,808,1528,112,"#f5ece0",r=15)
    f.txt(800,849,"检验同构性的条件：先演化再映射 ≈ 先映射再演化",30,GOLD,True)
    f.txt(800,891,"比较快慢响应、事件门控、长期趋势和扰动恢复；不宣称具体物理方程完全相同。",25,INK)
    f.save()

if __name__ == "__main__":
    overview(); pressure(); rain(); erosion(); timescales(); correspondence()
