async function fetchUserLinks() {

    const token = localStorage.getItem("access_token")
    const message = document.getElementById("message")
    const tableBody = document.getElementById("linksTable")

    if (!token) {
        window.location.href = "login.html"
        return
    }

    try {
        const response = await fetch("/link/my_links", {
            method: "GET",
            headers: {
                "Authorization": `Bearer ${token}`
            }
        })

        if (response.status === 401) {
            localStorage.removeItem("access_token")
            window.location.href = "login.html"
            return
        }

        if (!response.ok) {
            message.textContent = "Failed to fetch links."
            return
        }

        const links = await response.json()

        if (links.length === 0) {
            message.textContent = "You haven't created any links yet."
            return
        }

        for (const link of links) {

            const row = document.createElement("tr")

            // Original URL
            const longUrlCell = document.createElement("td")
            longUrlCell.textContent = link.long_url

            // Short URL
            const shortUrlCell = document.createElement("td")
            const anchor = document.createElement("a")

            const code = link.short_url.split("/").pop()
            anchor.href = `/link/${code}`
            anchor.textContent = anchor.href
            anchor.target = "_blank"
            anchor.rel = "noopener noreferrer"

            shortUrlCell.appendChild(anchor)

            // Creation date
            const dateCell = document.createElement("td")
            dateCell.textContent = new Date(link.created_at).toLocaleString()

            const actionCell = document.createElement("td")
            const deleteButton = document.createElement("button")
            deleteButton.textContent = "Delete"
            deleteButton.onclick = async () => {
                try {
                    const response = await fetch(`/link/${code}`, {
                        method: "DELETE",
                        headers: { Authorization: `Bearer ${token}` }
                    })
                    if (!response.ok) throw new Error("Delete failed")
                    row.remove()
                    message.textContent = tableBody.rows.length ? "" : "You haven't created any links yet."
                } catch (error) {
                    message.textContent = "Failed to delete link."
                }
            }
            actionCell.appendChild(deleteButton)

            // Add cells to row
            row.appendChild(longUrlCell)
            row.appendChild(shortUrlCell)
            row.appendChild(dateCell)
            row.appendChild(actionCell)

            // Add row to table
            tableBody.appendChild(row)
        }

    } catch (error) {
        console.error(error)
        message.textContent = "Something went wrong. Please try again."
    }
}

fetchUserLinks()
