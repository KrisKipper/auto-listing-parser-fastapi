const grid = document.getElementById("grid");
const meta = document.getElementById("meta");
const cardTpl = document.getElementById("cardTpl");
const refreshBtn = document.getElementById("refreshBtn");
const API_BASE =
  window.location.port === "5500" ? "http://127.0.0.1:8000" : "";

function formatDate(value) {
  if (!value) return "нет данных";
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return value;
  return d.toLocaleString("ru-RU");
}

function renderCars(cars) {
  grid.innerHTML = "";
  if (!cars.length) {
    grid.innerHTML = "<p>Пока нет данных. Нажмите `Обновить сейчас`.</p>";
    return;
  }

  const fragment = document.createDocumentFragment();

  cars.forEach((car) => {
    const node = cardTpl.content.cloneNode(true);
    node.querySelector(".photo").src = car.photo;
    node.querySelector(".title").textContent = `${car.brand} ${car.model}`.trim();
    node.querySelector(".year").textContent = car.year;
    node.querySelector(".mileage").textContent = car.mileage;
    node.querySelector(".price").textContent = car.price;
    const link = node.querySelector(".btn-link");
    link.href = car.source_url;
    fragment.appendChild(node);
  });

  grid.appendChild(fragment);
}

async function loadCars() {
  meta.textContent = "Загрузка...";
  try {
    const res = await fetch(`${API_BASE}/api/cars`);
    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`);
    }
    const payload = await res.json();
    meta.textContent = `Авто: ${payload.count}. Обновлено: ${formatDate(payload.updated_at)}`;
    renderCars(payload.cars || []);
  } catch (error) {
    meta.textContent = "Не удалось загрузить данные. Проверь, что backend запущен.";
    grid.innerHTML = "<p>Ошибка загрузки API. Запусти сервер и обнови страницу.</p>";
    console.error(error);
  }
}

refreshBtn.addEventListener("click", async () => {
  refreshBtn.disabled = true;
  refreshBtn.textContent = "Обновляем...";
  try {
    const res = await fetch(`${API_BASE}/api/sync`, { method: "POST" });
    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`);
    }
    await loadCars();
  } catch (error) {
    meta.textContent = "Не удалось запустить обновление. Проверь backend.";
    console.error(error);
  } finally {
    refreshBtn.disabled = false;
    refreshBtn.textContent = "Обновить сейчас";
  }
});

loadCars();
