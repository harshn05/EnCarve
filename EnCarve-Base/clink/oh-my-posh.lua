local encarve = os.getenv("ENCARVE_BASE")

if not encarve then
    error("ENCARVE_BASE is not defined")
end

local config = encarve .. "\\_OhMyPosh\\_themes\\encarve.omp.json"

load(io.popen(
    'oh-my-posh init cmd --config "' .. config .. '"'
):read("*a"))()