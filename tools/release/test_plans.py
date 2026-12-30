"""Offline regression checks for the editable workload plans included in each kit."""
from pathlib import Path
import runpy
from customize import read_plan, resolve, unique

HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[1]/"study"


def check_plans():
    answers = read_plan(STUDY/"windows-kit/suite/expected.json")
    signatures = []
    for platform in ("linux","windows-kit/suite"):
        stock = runpy.run_path(str(STUDY/platform/"workloads.py"))["tasks"]

        def check(plan):
            return resolve(plan,stock,answers)

        default, refs, base = check(read_plan(HERE/"tasks.json"))
        assert default==stock and refs==answers and base["profile"]=="standard"
        assert base["programs"]==204 and base==check({})[-1]
        task, _, one = check({"include":["gemm"]})
        assert list(task)==["gemm"] and one["programs"]==6
        assert one["screens"]==one["renders"]==[]
        assert "s_paths" not in check({"exclude":["p_paths"]})[0]
        assert list(check({"include":["p_paths"]})[0])==["p_paths","s_paths"]
        for name, count in (("short",36),("expanded",210)):
            config = read_plan(HERE/"examples"/(name+".json"))
            tasks, refs, plan = check(config)
            assert len(tasks)*6==plan["programs"]==count and plan["profile"]=="custom"
            assert plan["edited"]==["lcg"] and plan["added"]==["square_sum"]
            assert plan["renders"]==(["spheres"] if name=="short" else base["renders"])
            assert plan["screens"]==(["panel"] if name=="short" else base["screens"])
            assert "range(50000)" in tasks["lcg"][3]
            for i,seed in enumerate(range(7,12)):
                assert refs["square_sum"][i]==sum(k*k%1009 for k in range(seed,seed+100000))
                x,total = seed,0
                for _ in range(50000):
                    x = x*48271 % 2147483647
                    total += x%101
                assert refs["lcg"][i]==total
            signatures.append(plan["sha256"])
        edit, add = config["changes"]
        thread = dict(add,add="p_square",family="Threads",kernel=[
            "def kernel(seed, shard):","    total=I(0)","    for i in range(25000):",
            "        v=I(4*i+shard+seed)","        total=total+(v*v)%1009","    return float(total)"])
        tasks,refs,info = check({"changes":[thread]})
        assert info["programs"]==216 and refs["s_square"]==refs["p_square"]
        assert "part(seed,3)" in tasks["s_square"][3]
        for bad in ({"include":[]},{"include":["missing"]},{"include":["gemm","gemm"]},
                    {"exclude":["s_paths"]},{"include":["gemm"],"changes":[edit]},
                    {"changes":[add,add]},{"changes":[dict(edit,replace={"absent":"1"})]},
                    {"changes":[dict(add,expected=[1])]}, {"changes":[dict(add,add="../x")]},
                    {"changes":[dict(add,kernel=["import os"])]},{"extra":True}):
            try:
                check(bad)
            except ValueError:
                pass
            else:
                raise AssertionError(f"Invalid plan accepted: {bad}")
    assert signatures[:2]==signatures[2:] and signatures[0]!=signatures[1]
    try:
        unique([("include",None),("include",[])])
    except ValueError:
        pass
    else:
        raise AssertionError("Duplicate JSON fields accepted")
    print("Task plans, cross-platform fingerprints, independent answers and invalid edits checked.")


if __name__=="__main__":
    check_plans()
