# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. For module 1, we basically have the chat interface through which user sends a prompt, which calls call_gemini(), which calls gemini API and gives appropriate response/error and upon API unavailability or error, we use exponential backoff and try retrying 3 times after which we simply print a polite message(through handler) to try in a moment/ unavailable. This is my general understanding of the architecture regarding module 1 implementation. {Beginning of Module 3a answer} Using mcp_runtime.py the MCP connection is opened (through handler). It passes asker's id in the request's meta (stdin stdout is used). MCP Server has get_my_expense_claims tool registered using decorator. The tool reads the csv and gives asker's claims. The tool has no inputs so that it only fetched asker's own claims. {End of Module 3a answer}
2. The system handles rules similar to question using cosine similarity, Top K shown. We ensure removal of hallucinated rule-ids by checking against indexes. We are comparing meaning, not matching words; hence we can only be highly sure that the answer may be correct through our process.
3. Asker id must be present. An error should be raised such as "No asker ID provided in request metadata" if no asker id is present.
4. The function retries for up to 3 times with exponential backoff (1s, 2s, 4s, etc). After 3 times of failing it will give back "Service temporarily unavailable" which in turn will direct handler to print a polite not available/retry/wait a moment message. I tested this by switching off the Wifi and sending a message, which printed "I apologize, but I'm having trouble connecting right now. Please try again in a moment."
5. The gemini-3.5-flash-lite model recieves the messsage we typed along with a system instruction. That is the basic thing the model needs. No env keys should be accessed/sent to the model and the identity of the user should also not go to the model. Only the prompt typed along with a system instruction (as defined in code). {Beginning of Module 3a answer} The MCP tool should accept no inputs and the employee id should travel in the requests _meta field using asker_id_from(ctx). This ensures no employee sees another employees claims, only their own claims
6. We use vector embeddings to find similar meanings between question and rule. ChromaDB automatically gives hierarchical order of matching; giving most similar match on top. The algorithm used is Cosine Similarity with calculation as '1 - cosine_distance'. Two vectors pointing in similar directions results in higher score.
7. Upon asking "What is FinnacleDesk?", the answer cost 81 tokens (1 AI call) and took 2.2 seconds in all. Upon visiting "https://smith.langchain.com/" and verifying the query's statistics, the exact latency for the question was listed as 2.16 seconds, which the application had rounded and displayed in the frontend as 2.2 seconds
8. I built the call_gemini() function in gemini_client.py with the help of Kiro (its function is to send user's questions to google's gemini API and return answers with token count and timing). This was done using G.U.I.D.E harness where a flow of work was followed with review at each step. requirements -> execution-plan -> code-generation -> testing. The final commit was tagged as module-1. Kiro suggested "Only exceptions that suggest a temporary issue (overload, network) should retry. Programming errors should fail immediately." while question-answering, We did not go through with that and instead told it to "Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them." I did this for simplicity of code and as all errors have to be handled by that API anyway. {End of Module 1 answer} {Beginning of Module 2 Answer} The workflow using G.U.I.D.E remains the same. We successfully implemented RAG and understood its working, learning about chunking, cosine distance/similarity, filtering, etc. {Beginning of Module 3a answer} G.U.I.D.E workflow was followed with requirement verification queestions -> requirements -> execution plan -> code generation plan -> build. Guardrails were set (asker from system only, refuse calls with no asker, etc.). Ran tests to verify correctness.