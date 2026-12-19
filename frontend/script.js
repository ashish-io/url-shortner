document.querySelector("form").addEventListener("submit", async function (event) {
  event.preventDefault();

  const longUrl = document.getElementById("urlInput").value;
  const result = document.getElementById("result");
  const token = localStorage.getItem("access_token");

  if (!token) {
    window.location.href = "login.html";
    return;
  }

  try {
    const response = await fetch("/link/shortern", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`
      },
      body: JSON.stringify({ long_url: longUrl })
    });

    if (response.status === 401) {
      localStorage.removeItem("access_token");
      window.location.href = "login.html";
      return;
    }

    const data = await response.json();
    if (!response.ok || !data.short_code) {
      result.textContent = typeof data.detail === "string" ? data.detail : "Could not shorten this URL.";
      return;
    }

    const link = document.createElement("a");
    link.href = `/link/${data.short_code}`;
    link.textContent = link.href;
    result.replaceChildren(link);
  } catch {
    result.textContent = "Could not shorten this URL. Please try again.";
  }
});
