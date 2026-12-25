// The 3-month path: 91 lessons, one a day. The other lessons stay in the library as extra lessons.
const CORE=`1.1 1.2 1.3 1.5 1.6 2.1 2.2
2.3 2.4 3.1 3.2 3.3 3.4 3.5
3.6 4.2 4.3 4.4 4.5 4.6 5.1
5.2 5.3 5.4 5.5 5.6 6.1 6.2
6.3 6.4 6.5 6.6 7.1 7.2 7.3
7.4 7.5 7.6 8.1 8.2 8.3 8.4
8.5 8.6 9.1 9.2 9.3 10.1 10.2
10.3 10.4 10.5 10.6 11.1 11.2 11.3
11.4 11.5 11.6 31.1 31.2 31.3 31.4
31.5 31.6 31.7 12.1 12.2 12.3 12.4
13.2 14.1 14.2 14.3 14.5 14.6 15.6
16.1 16.2 16.3 16.4 16.6 23.1 23.2
23.3 26.2 26.4 27.6 28.2 26.1 26.7`.split(/\s+/).map(x=>{const[a,b]=x.split(".");return"w"+a.padStart(2,"0")+"d"+b});
const CORE_WEEKS=["Python and your first model calls","Your own agent, and AWS basics","Put it online, and automate it","Agents on AgentCore","Search in your own documents (RAG)","Connect systems with MCP, and test honestly","Release safely, and split the work","Teams of agents, and how they are attacked","Approvals, records and external guardrails","Prove the guardrails, then face a storm","Work with other companies' agents","Run it like a serious system","Win the customer, the role and the idea"];
