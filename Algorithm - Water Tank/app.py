from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

def trap(nums):
    left = 0
    right = len(nums) - 1
    leftMax = 0
    rightMax = 0
    res = 0
    water = [0] * len(nums)   # water stored per block (for SVG drawing)

    while left <= right:
        if nums[left] <= nums[right]:
            if nums[left] >= leftMax:
                leftMax = nums[left]
            else:
                res += leftMax - nums[left]
                water[left] = leftMax - nums[left]
            left += 1
        else:
            if nums[right] >= rightMax:
                rightMax = nums[right]
            else:
                res += rightMax - nums[right]
                water[right] = rightMax - nums[right]
            right -= 1

    return res, water

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/solve", methods=["POST"])
def solve():
    data = request.get_json()
    raw = data.get("blocks", [])
    # accept both "0,2,4,5" as one string or an array of values
    if isinstance(raw, str):
        raw = raw.replace(",", " ").split()
    nums = []
    for x in raw:
        x = str(x).strip()
        if x != "":
            nums.append(int(x))
    if not nums or any(n < 0 for n in nums):
        return jsonify({"error": "Enter block heights as non-negative integers."}), 400
    total, water = trap(nums)
    return jsonify({"blocks": nums, "water": water, "total": total})

if __name__ == "__main__":
    app.run(debug=True)