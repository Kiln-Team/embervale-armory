-- Exports the game's knowledge queries (what a topic, recipe or journal entry can depend on): one line per query.
local db = game.assets.get_resources_by_type("keen::GameKnowledgeQueryResourceDb")[1].data
local out = {"demo\t" .. tostring(db.demoKnowledgeId.id.value) .. "\tplayerStart\t" .. db.playerQueryStartIndex .. "\tnpc\t" .. db.npcQueryCount .. "\truntimePlayerStart\t" .. db.runtimePlayerQueryStartIndex}
for i = 1, #db.queries do
	local q = db.queries[i]
	local a = {}
	for k = 1, #q.actions do local x = q.actions[k]; a[k] = x.name .. "|" .. tostring(x.type) .. "|" .. x.query.knowledgeOrQueryId.value .. "|" .. tostring(x.query.type) .. "|" .. tostring(x.query.compareOperator) .. "|" .. x.query.compareValue .. "|inv " .. tostring(x.invertResult) .. "|idx " .. x.queryIndex end
	out[#out + 1] = table.concat({i, q.name, q.queryId.id.value, q.queryIndex, tostring(q.type), tostring(q.isPlayerQuery), tostring(q.invertResult), q.knowledgeId.id.value, tostring(q.compareOperation), q.compareValue, q.worldRelevantFlags, table.concat(a, " ; ")}, "\t")
end
io.export("queries.tsv", table.concat(out, "\n"))
print("queries: done " .. #db.queries)
