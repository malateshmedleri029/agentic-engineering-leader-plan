// The 3-month path: 91 lessons, one a day. The other lessons stay in the library as extra lessons.
const CORE=`1.1 1.2 1.3 1.5 1.6 2.1 2.2
2.3 2.4 3.1 3.2 3.3 3.4 3.5
3.6 4.2 4.3 4.4 4.5 4.6 5.1
5.2 5.3 5.4 5.5 5.6 6.1 6.2
6.3 6.4 6.5 6.6 7.1 7.2 7.3
7.4 7.5 7.6 8.1 8.2 8.3 8.4
8.5 8.6 9.1 9.2 9.3 10.1 10.2
10.3 10.5 10.6 11.1 11.2 11.3
11.4 11.5 11.6 31.1 31.2 31.3 31.4
31.5 31.6 32.1 12.1 12.2 12.3 12.4
13.2 14.1 14.2 14.3 14.5 14.6 15.6
16.1 16.2 16.3 16.4 32.2 32.3 32.4 16.6 23.1 23.2
23.3 26.2 27.6 28.2 26.1`.split(/\s+/).map(x=>{const[a,b]=x.split(".");return"w"+a.padStart(2,"0")+"d"+b});
const CORE_WEEKS=["Python and your first model calls","Your own agent, and AWS basics","Put it online, and automate it","Agents on AgentCore","Search in your own documents (RAG)","Connect systems with MCP, and test honestly","Release safely, and split the work","Teams of agents, and how they are attacked","Approvals, records and external guardrails","Prove the guardrails, then face a storm","Work with other companies' agents","Run it like a serious system","Win the customer, the role and the idea"];
// Lessons that need no AWS account and cost nothing.
const NOAWS=new Set(["w01d1","w01d2","w01d3","w01d4","w01d5","w01d6","w01d7","w02d7","w03d7","w04d7","w05d7","w06d1","w07d1","w07d4","w07d7","w08d2","w08d7","w09d7","w10d1","w10d7","w11d1","w11d4","w11d5","w11d7","w12d1","w12d4","w12d7","w13d1","w13d2","w13d4","w13d6","w13d7","w14d1","w14d2","w14d3","w14d5","w14d6","w14d7","w15d7","w16d2","w16d4","w16d6","w17d2","w17d3","w17d5","w17d6","w17d7","w18d1","w18d2","w18d3","w18d5","w18d7","w23d1","w23d2","w23d3","w26d2","w26d4","w26d7","w27d6","w28d2","w31d1","w31d7"]);
