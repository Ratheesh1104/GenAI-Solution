function solve() {
    const nums = document.getElementById("input").value.trim().split(",");  // split on comma
    fetch("/solve", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({blocks: nums})
    })
    .then(r => r.json())
    .then(data => {
        if (data.error) { alert(data.error); return; }
        document.getElementById("result").innerText = "Total water stored: " + data.total + " units";
        drawSVG(data.blocks, data.water);
    });
}

function drawSVG(blocks, water) {
    const w = 40, gap = 4, H = 200;
    const maxH = Math.max(...blocks, 1);
    const svgW = blocks.length * (w + gap);
    let svg = `<svg width="${svgW + gap}" height="${H + 30}" xmlns="http://www.w3.org/2000/svg">`;
    svg += `<line x1="0" y1="${H}" x2="${svgW + gap}" y2="${H}" stroke="#333" stroke-width="2"/>`;

    blocks.forEach((b, i) => {
        const x = i * (w + gap);
        const bh = (b / maxH) * (H - 20);
        // water sits on top of block
        if (water[i] > 0) {
            const wh = (water[i] / maxH) * (H - 20);
            const wy = H - bh - wh;
            svg += `<rect class="water" x="${x}" y="${wy}" width="${w}" height="${wh}"/>`;
        }
        // block
        svg += `<rect class="block" x="${x}" y="${H - bh}" width="${w}" height="${bh}"/>`;
        svg += `<text x="${x + w/2}" y="${H + 20}" font-size="12" text-anchor="middle">${b}</text>`;
    });

    svg += `</svg>`;
    document.getElementById("chart").innerHTML = svg;
}