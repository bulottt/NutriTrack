document.addEventListener("DOMContentLoaded", () => {
    const form = document.querySelector('[data-fetch="diary"]');
    if (!form) return;

    form.addEventListener("submit", async (event) => {
        event.preventDefault();

        const message = document.getElementById("diary-message");
        const formData = new FormData(form);

        const payload = {
            product_id: Number(formData.get("product_id")),
            weight: Number(formData.get("weight")),
            meal_type: formData.get("meal_type"),
            eaten_at: new Date(formData.get("eaten_at")).toISOString()
        };

        try {
            const response = await fetch(form.action.replace("/diary", "/api/diary"), {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.detail || "Не удалось добавить запись");
            }

            const emptyRow = document.getElementById("empty-diary");
            if (emptyRow) emptyRow.remove();

            const entry = result.entry;
            const row = document.createElement("tr");
            row.id = `entry-${entry.id}`;

            const values = [
                entry.eaten_at, entry.meal_type, entry.product_name,
                `${entry.weight} г`, entry.calories, entry.proteins,
                entry.fats, entry.carbs, entry.cost
            ];

            values.forEach((value) => {
                const cell = document.createElement("td");
                cell.textContent = value;
                row.appendChild(cell);
            });

            const actionCell = document.createElement("td");
            const deleteForm = document.createElement("form");
            deleteForm.method = "post";
            deleteForm.action = `/diary/${entry.id}/delete`;

            const deleteButton = document.createElement("button");
            deleteButton.type = "submit";
            deleteButton.className = "danger-link";
            deleteButton.textContent = "Удалить";

            deleteForm.appendChild(deleteButton);
            actionCell.appendChild(deleteForm);
            row.appendChild(actionCell);

            document.getElementById("diary-entries").prepend(row);
            message.textContent = result.message;
            message.hidden = false;
            form.reset();
        } catch (error) {
            message.textContent = error.message;
            message.className = "error";
            message.hidden = false;
        }
    });
});
