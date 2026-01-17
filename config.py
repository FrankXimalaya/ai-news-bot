"""
AI News Bot Configuration
"""
import os
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "output"
COOKIES_DIR = BASE_DIR / "cookies"
COOKIES_FILE = COOKIES_DIR / "x_cookies.json"

# Ensure directories exist
OUTPUT_DIR.mkdir(exist_ok=True)
COOKIES_DIR.mkdir(exist_ok=True)

# X.com accounts to follow
ACCOUNTS = [
    "shafu0x", "merit_systems", "x402scan", "the_bytecode", "zstmfhy",
    "bestplayeratlas", "LyraInTheFlesh", "goocarlos", "dify_ai", "github",
    "tuzi_ai", "pashov", "PashovAuditGrp", "PashovCapital", "opencode",
    "gregpr07", "browser_use", "binji_x", "ethereumfndn", "ctatedev",
    "Vercel", "v0", "StarNekOvO", "creatine_cycle", "mots_pod",
    "justalexoki", "AnjneyMidha", "csaba_kissi", "TheShamdoo", "domedotrun",
    "maxedapps", "runes_leo", "kevinma_dev_zh", "cyrilxuq", "riti2409",
    "thedankoe", "edendotso", "DarkEye495", "JustZht", "XCreators",
    "zhixianio", "craigzLiszt", "ycombinator", "scale_ai", "google",
    "meta", "snap", "lyft", "nasa", "rryssf_",
    "godofprompt", "ContrarianCurse", "ankitkr0", "blackanger", "brian_armstrong",
    "Coinbase", "researchhub", "newlimit", "tomjohn1028", "exo_tech_",
    "tittyrespecter", "wcm_inc", "ryancarson", "ampcode", "zarazhangrui",
    "allgarbled", "Hawstein", "sundarpichai", "DavidMoss", "solana",
    "SolanaFndn", "timburchett", "KnoxGov", "web3annie", "memewizd",
    "simplifyinAI", "blackboxai", "birdabo", "x", "Christianeth",
    "0xinfini", "donvito", "aibackends", "ALEngineered", "DBVolkov",
    "AdityaShips", "cellinlab", "ZaoWuJuZhen", "XiaohuoluFM", "CellNomad",
    "MelkeyDev", "mattshumer_", "HyperWriteAI", "OthersideAI", "GroqInc",
    "Etched", "Rork_App", "OpenRouterAI", "joshpuckett", "IterationDesign",
    "Upperstudy", "shl", "Gumroad", "IRSNews", "adamdangelo",
    "poe_platform", "BQnanqiao", "Bhavani_00007", "jarrodwatts", "abstractchain",
    "_catwu", "anthropicai", "indexventures", "dagster", "levelsio",
    "euacc", "pieter", "sirisensen", "ZeroZ_JQ", "LaurenceMister",
    "ai_for_success", "banteg", "dhh", "Jiaxi_Cui", "quantscience_",
    "somewheresy", "actualinc", "somewheresystem", "conceptcountry", "awnihannun",
    "apple", "justsisyphus", "marlowxbt", "samgoodwin89", "alchemy_run",
    "xqliu", "code_kartik", "TurboML", "stageeart", "bettershotsite",
    "KKaWSB", "wang__god", "binghe", "xiao_zcloak", "zCloakNetwork",
    "vlyai", "NUSingapore", "chengzi_95330", "bigbottle44", "the_smart_ape",
    "llm_san", "AirdropAlchemis", "solana_zh", "lianjinshushu", "techNmak",
    "abhi__br", "FuSheng_0306", "orionstar2016", "xuexuezi03", "maxhodak_",
    "dorsa_rohani", "tenstorrent", "nvidia", "petergyang", "AlexFinn",
    "aibytekat", "bcherny", "JefferyTatsuya", "ericjang11", "1x_tech",
    "austinit", "PMbackttfuture", "yyw2000", "karpathy", "EurekaLabsAI",
    "123olp", "tradecat_ai", "supezen", "victor_wu_eth", "MND_China",
    "interjc", "yokogaisha", "aliez_ren", "kevinkern", "0xLaughing",
    "GoKiteAI", "KiteAIChinese", "Kite_Frens_Eco", "KiteAIFDN", "yan5xu",
    "ManusAI_HQ", "hey_im_monica", "HinataMotivates", "akshaymarch7", "ixiaowenz",
    "trq212", "JohnONolan", "Ghost", "AlcoveNews", "permab3ar",
    "frankyluan", "garyvgroup", "Coinank", "megafun2025", "Dao_Trust",
    "bourneliu66", "withfolyd", "seclink", "arkuy99", "CoooolXyh",
    "leptonai", "zeaburapp", "strrlthedev", "followin_io_zh", "followin_io",
    "damianplayer", "agentintegrator", "amritwt", "poesdec", "wquguru",
    "durov", "telegram", "vkontakte", "claudeai", "hunterweb303",
    "gkcs_", "manateelazycat", "gefei55", "ScarletKc_", "skirano",
    "magicpathai", "brexHQ", "Uber", "Facebook", "ilovek8s",
    "vvcloud_oa", "tinyfool", "Web3Tinkle", "nofx_official", "bryan_johnson",
    "coolish", "WeWill_Rocky", "pengchujin", "AxtonLiu", "warpdotdev",
    "shandianshuo", "xuemanzi8848", "CharlesXue8848", "CharlesJA8848", "iamai_eth",
    "IntuitMachine", "CuiMao", "yetone", "lifesinger", "shao__meng",
    "wzhudev", "univerHQ", "ByteDanceTalk", "TencentGlobal", "alibabagroup",
    "Hickerzed", "dlnuba", "YOMIRGO", "ZetaChain_CH", "aulaylab",
    "lin_yiliu", "readswithravi", "sol_jingou", "tmel0211", "ambergroup_io",
    "IOSGVC", "peckshield", "zoomyzoomm", "BTC521", "cloakmk",
    "ChuTrieuViet", "cryptonerdcn", "laozhouhengmei", "dayangelcp", "StayWithGod111",
    "KensingtonRoyal", "Kai_Manifold", "dapperlabs", "animocabrands", "genies",
    "Avax", "dfinity", "joinrepublic", "Stacks", "akashnet_",
    "Milli0nairePath", "mindsetmachine", "MattWallace888", "Liminal1988", "USA_China_Talk",
    "USAmbChina", "rauchg", "Stv_Lynn", "FirstLabAI", "keyahayek",
    "monad_xyz", "cryptorbion", "NEO_Diver", "GoSailGlobal", "real_kai42",
    "hulu", "chems_zz", "1liax3", "_jasonwei", "alex_prompter",
    "LauraLoomer", "LoomerUnleashed", "Project_Veritas", "nityeshaga", "every",
    "TaNGSoFT", "PHILLYHEADLINE", "atrupar", "SnapStream", "AmericaPartyX",
    "kkone0x", "frxiaobei", "RobertMSterling", "GitHub_Daily", "BadUncleX",
    "lxfater", "heydave7", "ezshine", "philduan", "tesla",
    "augmentcode", "billywen_", "CryptoDoggyCN", "jh3yy", "shopify",
    "vikingmute", "mitsuhiko", "lastz321", "t_blom", "gocardless",
    "monzo", "hylarucoder", "JessePeltan", "dabiaoge", "antinertia",
    "lucis_life", "zite", "twin_labs", "arcads_ai", "fabric_vc",
    "_thefamily", "jsnnsa", "spawn", "HotmailfromSH", "lijigang",
    "SenRandPaul", "TechFlowPost", "BlockFlow_News", "TuurDemeester", "AldoButtazzoni",
    "ClaremontInst", "evilcos", "SlowMist_Team", "rubenhassid", "rookisaacman",
    "NASAAdmin", "TheoVon", "EmmanuelMacron", "victalk_eth25", "victalk_eth40",
    "victalk6886", "DeJob_Official", "econoar", "ShamsCharania", "ChandlerGuo",
    "macrotradecn", "memgrizz", "Sheridanblog", "PolymarketSport", "Polymarket",
    "TheDunkCentral", "DraftDummies", "DubsBetterr", "rainbetcom", "nikotaughtyou",
    "KnicksMuse", "KnicksFanTv", "cpthefanchise", "NBA_NewYork", "howardlutnick",
    "InTheLabBrand", "devinthelab", "samesfandiari", "watchplayback", "lightyrspod",
    "bluewirepods", "Gardas111", "CaptMarkKelly", "GabbyGiffords", "fs0c131y",
    "PredictaLabOff", "caiziboshi", "stephenasmith", "Siriusxm", "LetsGoWarriors",
    "zhoujunhong2024", "LegionHoops", "jacobryanortiz", "ESPN", "ESPNRadio",
    "CBSNews", "FOXNews", "CNN", "NBA2K", "GoIdenState",
    "statmuse", "momotea19", "TheMarketMemo", "StlightLeon", "MAI_MovieHQ",
    "ShanghaoJin", "0xKevin00", "DavidFBailey", "Nakamoto", "bitcoinmagazine",
    "TheBitcoinConf", "UTXOmgmt", "Web3FRZ", "cryptogoos", "cryptosymbiiote",
    "ChiefraFba", "cryptochiefss", "fengdogecoin", "BrantlyMillegan", "ethidorg",
    "ensdomains", "StockViking", "JayinKyiv", "CryptoPainter", "Vida_BWE",
    "DekuKing1", "feifan7686", "feifan86", "BitcoinNewsCom", "MaxCrypto",
    "saylor", "Strategy", "ycdjuduztc", "GordonGekko", "crypto_crib_",
    "WatcherGuru", "BTCPrice", "BTCHANFEIZI", "RealJakeBroe", "AndrewYang",
    "fwd_party", "humanityforward", "joinnoblemobile", "ScottPresler", "EarlyVoteAction",
    "JoJoFromJerz", "SenAdamSchiff", "McFaul", "donaldtusk", "Bitfatty",
    "bnbbzj", "beiyue66", "JamesAI", "NIAOBGE", "Tyx168",
    "joaomdmoura", "crewAIInc", "clearbit", "hubspot", "kingkksol",
    "whyeszhu", "whyes", "okzczc", "thankUcrypto", "Aoyingzhuli",
    "hebi555", "onevcat", "toupaiwang", "imvihv", "liangxihuigui",
    "liangxied", "xiaomucrypto", "LabSpeculation", "Jason60704294", "xm0x00",
    "EmberCN", "Crypto_Chanshi", "Saboo_Shubham_", "JimmyButler", "David_yc607",
    "SethAbramson", "xueqiu88", "My3amclub", "AlvaApp", "StephenKing",
    "Svwang1", "wanghao8080", "DefiyantlyFree", "geekbb", "QingQ77",
    "0xSunNFT", "grok", "gaoyu200812", "knowledgefxg", "justone_he",
    "Dentist_shock", "Lucas00_007", "tom_doerr", "English_IELTS66", "daluoseo",
    "LangChain", "LangChain_OSS", "LangChain_JS", "patrickbetdavid", "xiaokedada",
    "awilkinson", "_Sparling_", "Dribbble", "Serato", "Letterboxd",
    "AeroPress", "miantiao", "op7418", "xiaohu", "DeFi8362",
    "DujunX", "aidenybai", "amidotdev", "tychozzz", "globaltimesnews",
    "k_mahlburg", "leerob", "cursor_ai", "bitget", "LaLiga",
    "MotoGP", "UntoldFestival", "BitgetSupport", "PeteHegseth", "SecWar",
    "DeptofWar", "cryptomoon520", "niuniu255431", "dotyyds1234", "Rocky_Bitcoin",
    "syhily", "ApacheFlink", "oviswang", "mtrainier2020", "follow_clues",
    "WesternLensman", "mjallen0521", "allencontrol", "VitalikButerin", "samwcyo",
    "lijiuer1", "bishengkegs", "CoachDanGo", "damengchen", "btc100w100w",
    "niuge_eth", "GuntherEagleman", "lewangx", "FoloToy", "EleanorTerrett",
    "CryptoAmerica_", "FoxBusiness", "huahuayjy", "huagegegege", "FLS_OTC",
    "yihong0618", "TomasOnMarkets", "caiyue5", "ZS_JOSH", "baoshu88",
    "Sec_Noem", "POTUS", "fxtrader", "LiangJeff95", "AIatMeta",
    "utexasece", "Tsinghua_Uni", "Gummybear1771", "jojogh_007", "dotey",
    "skywind3000", "cj3214567667", "chumacn", "brc20niubi", "didengshengwu",
    "Phyrex_Ni", "DavidOndrej1", "Agent0ai", "chunxiangai", "bearliu",
    "yihui_indie", "fishbtcer", "leeoxiang", "Austen", "nathanisalive",
    "deedydas", "MenloVentures", "glean", "Cornell", "erchenlu1",
    "xbanboo", "meadowshadow", "yyds123888", "jack20230919", "Bitwux",
    "imcoinseek", "yayabinance", "btc_jx", "NiohBerg", "bennyjohnson",
    "klys7788", "AfgZoroastrian", "Elizabethofyou", "ViewsOfChris", "ShangguanJiewen",
    "RepMikeCollins", "TransportGOP", "NatResources", "housescience", "wukong2021",
    "Z_Lib_official", "xiaoyibtc", "scarlett4kids", "YeruiZhang", "BTCBruce1",
    "MSX_CN", "colinwu", "wublockchain", "wublockchain12", "jason_chen998",
    "benbybit", "_FORAB", "pmarca", "igeekbb", "liuwei16602825",
    "Coffee77788", "SenWarren", "wolfyxbt", "rami_hashimi", "williamlab",
    "Jason", "twistartups", "theallinpod", "launch", "founderuni",
    "tobi", "geesehowardt7", "lexfridman", "GlennLuk", "HealthCareInc",
    "Catalyte_io", "Investcorp", "TakeoffAI", "rcas1", "markchen90",
    "OpenAI", "11dizhu", "shijie808", "SelfSuccessSaga", "Dearme2_",
    "Ed_x0101", "RealAlexJones", "AJNlive", "thecryptoskanda", "hertzflow_xyz",
    "netanyahu", "0xCheshire", "yuyy614893671", "KyleSamani", "multicoin",
    "fwdind", "cyodyssey", "yzilabs", "BNBCHAIN", "cb_doge",
    "AutismCapital", "web3caff_zh", "0xNing0x", "Immutable", "Aptos",
    "eI4kZoucz3kLTOB", "BenWAGMI", "arbitrum", "TaraBull", "DOGE",
    "turingou", "Mooncat_lz", "hexiecs", "skyguoCypherium", "CypheriumChain",
    "pangyusio", "ohyishi", "TrumpDailyPosts", "ElenaRuseva1", "realdonaldtrump",
    "TomCottonAR", "SenTomCotton", "Jkylebass", "elizawakesup", "elizaOS",
    "AkshayNarisetti", "heypocket", "GeorgiaTech", "joinodf", "NarisettiGrants",
    "Keir_Starmer", "Captxueinshai", "Sajwani", "ClownWorld", "RpsAgainstTrump",
    "Geiger_Capital", "Boeing", "JMilei", "ArgMilei", "VivekGRamaswamy",
    "thatsKAIZEN", "foxshuo", "lspeth", "lexrus", "kirawontmiss",
    "libsoftiktok", "DearS_o_n", "henices", "yuzhouzhihui", "rickygervais",
    "shivon", "leonsu123", "cishanjia", "DeFiTeddy2020", "biteyecn",
    "Chaineye_tools", "connectfarm1", "PeterSchiff", "Dr_Singularity", "dlw20202020",
    "RupertLowe10", "restorebritain_", "TranslateMom",
]

# DeepSeek API configuration
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
DEEPSEEK_MODEL = "deepseek-chat"

# Output configuration
TOP_N = 5  # Number of top news to select

# Scraper configuration
HEADLESS = True  # Run browser in headless mode
PAGE_DELAY_MIN = 3  # Minimum delay between pages (seconds)
PAGE_DELAY_MAX = 8  # Maximum delay between pages (seconds)
SCROLL_COUNT = 3  # Number of times to scroll on each page
TWEETS_PER_ACCOUNT = 5  # Max tweets to fetch per account

# DeepSeek prompt template
PROMPT_TEMPLATE = """你是一个 AI 资讯编辑，风格轻松幽默，像给好兄弟分享新闻。

任务：
1. 从以下推文中选出最值得关注的 {top_n} 条
2. 为每条生成：标题（10字内）、摘要（50字内）、点评（一句话吐槽/评价）

选择优先级：
- 重大产品发布
- 技术突破
- 行业八卦/人事变动
- 有趣的项目/工具

点评风格：
- 接地气，像朋友聊天
- 可以带点梗和吐槽
- 不要太正式

输出格式（严格按此格式）：
🔥 [标题]
摘要：[摘要内容]
💬 [点评]
🔗 [原文链接]

---

以下是今天抓取的推文：

{tweets}
"""
