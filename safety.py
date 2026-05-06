def abort(results,threshold):
    total=len(results)
    fb = sum(1 for _,_,c in results if c=="low")
    ratio=fb/total if total else 0
    print(f"Fallback ratio: {ratio:.2%}")
    return ratio>threshold
