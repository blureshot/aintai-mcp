import asyncio, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def run():
    params = (
        StdioServerParameters(
            command="docker", args=["run", "--rm", "--network=none", "-i", sys.argv[1]]
        )
        if len(sys.argv) > 1
        else StdioServerParameters(command=sys.executable, args=["server.py"])
    )
    async with stdio_client(params) as streams, ClientSession(*streams) as client:
        init = await client.initialize()
        print("initialize OK", init.protocolVersion)
        tools = (await client.list_tools()).tools
        assert {t.name for t in tools} == cases.keys() and all(
            t.annotations.readOnlyHint for t in tools
        )
        print("tools/list OK", len(tools))
        for name, (args, verify) in cases.items():
            r = await client.call_tool(name, args)
            assert not r.isError and verify(r.structuredContent), r
            print("tools/call OK", name)
        assert (await client.call_tool(next(iter(cases)), {})).isError
        print("invalid input rejected")


cases = {
    "analyze_readability": (
        dict(text="The cat sat."),
        lambda r: (
            abs(r["flesch_kincaid_grade"] + 2.62) < 1e-6
            and r["avg_word_length"] == 3
            and abs(r["gunning_fog"] - 1.2) < 1e-6
        ),
    ),
    "analyze_burstiness": (
        dict(text="Go! Go home now."),
        lambda r: r["variance"] == 1 and r["mean"] == 2,
    ),
    "analyze_lexical_diversity": (
        dict(text="Go home go home now", n=2),
        lambda r: (
            r["type_token_ratio"] == 0.6
            and r["hapax_legomena"] == 1
            and r["ngram_repetition_rate"] == 0.25
        ),
    ),
    "estimate_llm_tokens": (
        dict(text="hello", context_window=2, reserve=1),
        lambda r: r["overflow"] == 1 and not r["fits"],
    ),
}
asyncio.run(run())
