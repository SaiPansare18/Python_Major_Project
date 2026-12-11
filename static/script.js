// Talks to the Flask API. textContent is used everywhere so file contents can never run as HTML.
const $ = (id) => document.getElementById(id);

async function call(url, options) {
  const res = await fetch(url, options);
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || "Something went wrong.");
  return data;
}

function say(text, isError) {
  $("search-msg").textContent = text;
  $("search-msg").className = isError ? "msg error" : "msg";
}

$("search-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const btn = e.target.querySelector("button");
  const box = $("codes");
  box.replaceChildren();
  btn.disabled = true;
  say("Searching...");
  const form = new FormData();
  if ($("file").files[0]) form.append("file", $("file").files[0]);
  form.append("lines", $("lines").value);
  try {
    const d = await call("/api/search", { method: "POST", body: form });
    say(d.count === 0 ? "No error codes found." : `Found ${d.count} error code(s) (stops after 20).`);
    d.codes.forEach((c) => {
      const li = document.createElement("li");
      li.textContent = c;
      box.appendChild(li);
    });
  } catch (err) {
    say(err.message, true);
  }
  btn.disabled = false;
});

$("mem-btn").addEventListener("click", async () => {
  const out = $("mem-out");
  try {
    const d = await call("/api/memory");
    out.replaceChildren();
    [["List", d.list], ["Generator", d.generator]].forEach(([name, size]) => {
      const label = document.createElement("div");
      label.className = "bar-label";
      label.textContent = `${name}: ${size.toLocaleString()} bytes`;
      const bar = document.createElement("div");
      bar.className = "bar";
      bar.style.width = Math.max((size / d.list) * 100, 1) + "%";
      out.append(label, bar);
    });
  } catch (err) {
    out.textContent = err.message;
  }
});

$("test-btn").addEventListener("click", async () => {
  const table = $("test-table");
  const body = table.querySelector("tbody");
  try {
    const rows = await call("/api/tests");
    body.replaceChildren();
    rows.forEach((r) => {
      const tr = document.createElement("tr");
      const cells = [r.type, r.input, r.count, Array.isArray(r.output) ? JSON.stringify(r.output) : r.output];
      cells.forEach((v, i) => {
        const td = document.createElement("td");
        td.textContent = v;
        if (i === 3) td.className = "out";
        tr.appendChild(td);
      });
      body.appendChild(tr);
    });
    table.hidden = false;
  } catch (err) {
    alert(err.message);
  }
});
