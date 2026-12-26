class Solution:
    def maxEarnings(self, n: int) -> None:
        building = [
            (5,1500, "T"),
            (4, 1000, "P"),
            (10, 2000, "C")
        ]

        dp = [0]*(n+1)
        track = [""]*(n+1) 

        for t in range(n+1):
            for time, rate, name in building:
                finish = t + time

                if finish <= n:
                    earning = (n-finish)*rate

                    if dp[t]+earning > dp[finish]:
                        dp[finish] = dp[t]+earning
                        track[finish] = track[t] + str(name) + " " 

        return max(dp), track[dp.index(max(dp))]


n = 13
sol = Solution()
print(sol.maxEarnings(n))
