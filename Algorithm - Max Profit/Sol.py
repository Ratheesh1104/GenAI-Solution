class Solution:
    def maxEarnings(self, n):

        building = [
            (5, 1500, "T"),
            (4, 1000, "P"),
            (10, 2000, "C")
        ]

        dp = [0] * (n + 1)
        track = [[] for _ in range(n + 1)]
        track[0] = [""]

        for t in range(n + 1):
            for time, rate, name in building:
                finish = t + time
                if finish < n:
                    earning = dp[t] + (n - finish) * rate

                    if earning > dp[finish]:
                        dp[finish] = earning
                        track[finish] = []

                    if earning == dp[finish]:
                        for s in track[t]:
                            track[finish].append(s + name)
        best = max(dp)

        print("Max Earnings:", best)

        print("Valid Combinations:")
        for i in range(n + 1):
            if dp[i] == best:
                for s in track[i]:
                    print(f"T: {s.count('T')}, P: {s.count('P')}, C: {s.count('C')}")

n = 49
sol = Solution()
sol.maxEarnings(n)