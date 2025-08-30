document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".toggle-complete").forEach(cb => {
    cb.addEventListener("change", async (e) => {
      const taskId = e.target.dataset.taskId;
      try {
        const res = await fetch(`/toggle/${taskId}`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({})
        });
        const data = await res.json();
        if (data.ok) {
          // index: 未完了リストでは完了したら要素を隠す
          const li = e.target.closest("li");
          if (li && location.pathname === "/") {
            li.style.transition = "opacity 0.2s ease";
            li.style.opacity = "0";
            setTimeout(() => li.remove(), 200);
          } else {
            // /all では打消し線の切替にとどめる（簡易）
            const title = li.querySelector("span.text-lg");
            if (title) {
              title.classList.toggle("line-through");
              title.classList.toggle("text-gray-500");
            }
          }
        } else {
          alert("更新に失敗しました。");
          e.target.checked = !e.target.checked;
        }
      } catch (err) {
        console.error(err);
        alert("通信エラーが発生しました。");
        e.target.checked = !e.target.checked;
      }
    });
  });
});