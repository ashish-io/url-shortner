document.querySelector("form").addEventListener("submit", async function (event) {
  event.preventDefault();

  const longUrl = document.getElementById("urlInput").value;
  const result = document.getElementById("result");
  const token = localStorage.getItem("access_token");

  if (!token) {
    window.location.href = "index.html";
    return;
  }

  let response;
  try {
    response = await fetch("/link/shortern", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`
      },
      body: JSON.stringify({ long_url: longUrl })
    });
  } catch {
    result.textContent = "Could not reach the server. Check your connection and try again.";
    return;
  }

  if (response.status === 401) {
    localStorage.removeItem("access_token");
    window.location.replace("index.html");
    return;
  }

  const data = await response.json().catch(() => null);
  if (!response.ok) {
    if (response.status === 422) {
      result.textContent = "Enter a valid URL starting with http:// or https://.";
    } else {
      result.textContent = typeof data?.detail === "string"
        ? data.detail
        : `The server could not shorten this URL (HTTP ${response.status}).`;
    }
    return;
  }

  if (!data?.short_code) {
    result.textContent = "No short code was returned. Check My links before trying again.";
    return;
  }

  const link = document.createElement("a");
  link.href = `/link/${data.short_code}`;
  link.textContent = link.href;
  result.replaceChildren(link);
});
