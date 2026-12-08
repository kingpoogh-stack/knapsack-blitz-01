import os
import sys
import bisect

def solve():
    input_dir = "/input"
    if not os.path.exists(input_dir):
        return
    files = os.listdir(input_dir)
    in_files = [f for f in files if f.endswith(".in")]
    if not in_files:
        return
    in_filename = in_files[0]
    base_id = in_filename[:-3]
    
    in_path = os.path.join(input_dir, in_filename)
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"{base_id}.out")
    
    with open(in_path, "rb") as f:
        data = f.read()
    
    tokens = iter(data.split())
    try:
        T_bytes = next(tokens)
    except StopIteration:
        return
    T = int(T_bytes)
    
    out_lines = []
    
    for _ in range(T):
        N = int(next(tokens))
        W = int(next(tokens))
        
        items = []
        for _ in range(N):
            wt = int(next(tokens))
            val = int(next(tokens))
            if val > 0 and wt <= W:
                items.append((wt, val))
                
        if not items:
            out_lines.append(b"0")
            continue
            
        # Method 4: All-Fit
        total_weight = sum(wt for wt, val in items)
        if total_weight <= W:
            total_val = sum(val for wt, val in items)
            out_lines.append(str(total_val).encode())
            continue
            
        n = len(items)
        
        # Method 1: Capacity DP
        if n * W <= 2_000_000:
            dp = [0] * (W + 1)
            for wt, val in items:
                if wt <= W:
                    dp[wt:] = [a if a >= b + val else b + val for a, b in zip(dp[wt:], dp)]
            out_lines.append(str(dp[W]).encode())
            continue
            
        # Method 2: Value DP
        total_value = sum(val for wt, val in items)
        if n * total_value <= 2_000_000:
            INF = W + 1
            min_wt = [INF] * (total_value + 1)
            min_wt[0] = 0
            for wt, val in items:
                for v in range(total_value, val - 1, -1):
                    prev = min_wt[v - val]
                    if prev != INF:
                        new_w = prev + wt
                        if new_w < min_wt[v]:
                            min_wt[v] = new_w
            best_v = total_value
            while best_v > 0 and min_wt[best_v] > W:
                best_v -= 1
            out_lines.append(str(best_v).encode())
            continue
            
        # Method 3: Meet-in-the-Middle
        if n <= 30:
            mid = n // 2
            left = items[:mid]
            right = items[mid:]
            
            def get_subsets(lst):
                subsets = [(0, 0)]
                for wt, val in lst:
                    new_subsets = []
                    for sw, sv in subsets:
                        nw, nv = sw + wt, sv + val
                        if nw <= W:
                            new_subsets.append((nw, nv))
                    if new_subsets:
                        combined = sorted(subsets + new_subsets, key=lambda x: (x[0], -x[1]))
                        pruned = []
                        min_v = -1
                        for w, v in combined:
                            if v > min_v:
                                pruned.append((w, v))
                                min_v = v
                        subsets = pruned
                return subsets
                
            left_subsets = get_subsets(left)
            right_subsets = get_subsets(right)
            
            right_subsets.sort(key=lambda x: x[0])
            right_filtered = []
            max_v = -1
            for w, v in right_subsets:
                if v > max_v:
                    right_filtered.append((w, v))
                    max_v = v
            
            r_weights = [x[0] for x in right_filtered]
            r_values = [x[1] for x in right_filtered]
            
            best = 0
            for lw, lv in left_subsets:
                rem = W - lw
                if rem < 0:
                    continue
                idx = bisect.bisect_right(r_weights, rem) - 1
                if idx >= 0:
                    cand = lv + r_values[idx]
                    if cand > best:
                        best = cand
            out_lines.append(str(best).encode())
            continue
            
        # Fallback capacity DP
        dp = [0] * (W + 1)
        for wt, val in items:
            if wt <= W:
                dp[wt:] = [a if a >= b + val else b + val for a, b in zip(dp[wt:], dp)]
        out_lines.append(str(dp[W]).encode())
        
    with open(out_path, "wb") as f:
        f.write(b"\n".join(out_lines) + b"\n")

if __name__ == "__main__":
    solve()
