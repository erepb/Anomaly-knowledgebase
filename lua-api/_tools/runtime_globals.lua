local out = {}
local function isC(f) local ok, i = pcall(debug.getinfo, f, "S"); return ok and i and i.what == "C" end
for _, ns in ipairs({"_G","level","game","weather","hud_adjust","debug_render","relation_registry","actor_stats","shader_bus","ActorMenu","main_menu","mcp","ImGui","lfs","marshal","bit","math","string","table","os","io","debug","jit"}) do
  local t = ns == "_G" and _G or _G[ns]; local names = {}
  for k, v in pairs(t) do if type(v) == "function" and isC(v) then names[#names+1] = tostring(k) end end
  table.sort(names); out[#out+1] = ns .. "|" .. table.concat(names, ",")
end
local ud = {}
for k, v in pairs(_G) do if type(v) == "userdata" then ud[#ud+1] = k end end
table.sort(ud); out[#out+1] = "USERDATA|" .. table.concat(ud, ",")
return table.concat(out, "\n")
