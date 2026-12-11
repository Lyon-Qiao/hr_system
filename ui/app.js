"use strict";

/* =========================================================
 * 基础工具
 * =======================================================*/
const API_BASE = "/api/v1";

function esc(value) {
  return String(value === undefined || value === null ? "" : value).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[c]));
}

function money(value) {
  return Number(value || 0).toLocaleString("zh-CN");
}

function thisMonth() {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`;
}

function today() {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}

function datePart(value) {
  return value ? String(value).slice(0, 10) : "-";
}

function toast(message, type) {
  const box = document.getElementById("toast");
  box.textContent = message;
  box.className = `toast show ${type || ""}`;
  clearTimeout(toast._timer);
  toast._timer = setTimeout(() => { box.className = "toast"; }, 2800);
}

async function request(method, path, options) {
  const opts = options || {};
  let url = API_BASE + path;
  if (opts.query) {
    const params = new URLSearchParams();
    Object.entries(opts.query).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== "") params.append(key, value);
    });
    const query = params.toString();
    if (query) url += "?" + query;
  }

  let response;
  try {
    response = await fetch(url, {
      method,
      headers: opts.body !== undefined ? { "Content-Type": "application/json" } : {},
      body: opts.body !== undefined ? JSON.stringify(opts.body) : undefined,
    });
  } catch (error) {
    throw new Error("无法连接后端服务，请确认 python main.py 已启动");
  }

  let payload = null;
  try { payload = await response.json(); } catch (error) { payload = null; }

  if (!payload || typeof payload.code !== "number") {
    throw new Error(`请求失败（HTTP ${response.status}）`);
  }
  if (payload.code !== 2000) {
    let message = payload.message || "请求失败";
    if (payload.code === 4222 && Array.isArray(payload.data) && payload.data.length) {
      message = "参数非法：" + payload.data.map((item) => item.msg).join("；");
    }
    const err = new Error(message);
    err.code = payload.code;
    throw err;
  }
  return payload.data;
}

/* =========================================================
 * 弹窗与表单
 * =======================================================*/
function closeModal() {
  document.getElementById("modal-root").innerHTML = "";
}

function openModal(config) {
  const root = document.getElementById("modal-root");
  root.innerHTML = `
    <div class="modal-mask">
      <div class="modal">
        <div class="modal-head">
          <h3>${esc(config.title)}</h3>
          <button type="button" class="icon-btn" id="modal-x">×</button>
        </div>
        <form id="modal-form">
          <div class="modal-body">${config.body || ""}</div>
          <div class="modal-actions">
            <button type="button" class="btn ghost" id="modal-cancel">取消</button>
            <button type="submit" class="btn primary">${esc(config.submitText || "保存")}</button>
          </div>
        </form>
      </div>
    </div>`;

  const close = () => closeModal();
  root.querySelector("#modal-x").onclick = close;
  root.querySelector("#modal-cancel").onclick = close;
  root.querySelector(".modal-mask").addEventListener("click", (event) => {
    if (event.target.classList.contains("modal-mask")) close();
  });

  const form = root.querySelector("#modal-form");
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const button = form.querySelector('button[type="submit"]');
    const original = button.textContent;
    button.disabled = true;
    button.textContent = "提交中…";
    try {
      await config.onSubmit(new FormData(form));
      closeModal();
    } catch (error) {
      toast(error.message, "error");
      button.disabled = false;
      button.textContent = original;
    }
  });
}

function field(label, name, options) {
  const opts = options || {};
  const type = opts.type || "text";
  const required = opts.required === false ? "" : "required";
  const placeholder = opts.placeholder || "";
  const value = opts.value === undefined || opts.value === null ? "" : opts.value;

  if (opts.options) {
    const items = opts.options.map((item) => (
      `<option value="${esc(item.value)}" ${String(item.value) === String(value) ? "selected" : ""}>${esc(item.label)}</option>`
    )).join("");
    return `<label class="field"><span>${esc(label)}</span><select name="${name}" ${required}>${items}</select></label>`;
  }

  const extra = [
    opts.min !== undefined ? `min="${esc(opts.min)}"` : "",
    opts.max !== undefined ? `max="${esc(opts.max)}"` : "",
    opts.step ? `step="${esc(opts.step)}"` : "",
  ].filter(Boolean).join(" ");

  return `<label class="field"><span>${esc(label)}</span>
    <input name="${name}" type="${type}" value="${esc(value)}" placeholder="${esc(placeholder)}" ${required} ${extra}>
  </label>`;
}

function confirmAction(message) {
  return window.confirm(message);
}

/* =========================================================
 * 下拉选项与分页
 * =======================================================*/
async function loadDepartmentOptions() {
  const data = await request("GET", "/departments", { query: { page: 1, page_size: 100 } });
  return data.items.map((item) => ({ value: item.id, label: `${item.name}（${item.headcount}人）` }));
}

async function loadRoleOptions() {
  const data = await request("GET", "/roles", { query: { page: 1, page_size: 100 } });
  return data.items.map((item) => ({ value: item.id, label: item.name }));
}

async function loadEmployeeOptions() {
  const data = await request("GET", "/employees", { query: { page: 1, page_size: 100 } });
  return data.items.map((item) => ({ value: item.id, label: `${item.employee_no} ${item.name}` }));
}

function pagerHtml(total, page, pageSize) {
  const pages = Math.max(1, Math.ceil((total || 0) / (pageSize || 10)));
  return `<div class="pager">
      <span>共 ${total || 0} 条，第 ${page} / ${pages} 页</span>
      <div>
        <button type="button" class="btn ghost" data-page="${page - 1}" ${page <= 1 ? "disabled" : ""}>上一页</button>
        <button type="button" class="btn ghost" data-page="${page + 1}" ${page >= pages ? "disabled" : ""}>下一页</button>
      </div>
    </div>`;
}

function bindPager(container, onChange) {
  container.querySelectorAll("[data-page]").forEach((button) => {
    button.addEventListener("click", () => {
      if (!button.disabled) onChange(Number(button.dataset.page));
    });
  });
}

function statusTag(status) {
  if (status === "正常") return '<span class="tag ok">正常</span>';
  if (status === "迟到") return '<span class="tag warn">迟到</span>';
  if (status === "缺勤") return '<span class="tag bad">缺勤</span>';
  return `<span class="tag muted">${esc(status)}</span>`;
}

function emptyRow(colspan) {
  return `<tr><td colspan="${colspan}" class="empty">暂无数据</td></tr>`;
}

/* =========================================================
 * 视图状态
 * =======================================================*/
const ui = {
  employees: { page: 1, employee_no: "", name: "", department_id: "", archive: "未归档" },
  roles: { page: 1 },
  departments: { page: 1, detailId: null, detailMonth: thisMonth() },
  salaries: { page: 1, employee_id: "", department_id: "", month: "", min_amount: "", max_amount: "" },
  attendance: { page: 1, employee_id: "", department_id: "", date_from: "", date_to: "", status: "" },
  reports: { month: thisMonth(), deptId: "", month2: thisMonth() },
};

/* =========================================================
 * 员工管理
 * =======================================================*/
async function renderEmployees(container) {
  const state = ui.employees;
  const departments = await loadDepartmentOptions().catch(() => []);
  const roles = await loadRoleOptions().catch(() => []);

  container.innerHTML = `
    <div class="card">
      <div class="filters">
        <label>工号<input id="f-no" value="${esc(state.employee_no)}" placeholder="精确匹配"></label>
        <label>姓名<input id="f-name" value="${esc(state.name)}" placeholder="模糊匹配"></label>
        <label>部门<select id="f-dept">
          <option value="">全部</option>
          ${departments.map((d) => `<option value="${esc(d.value)}" ${String(state.department_id) === String(d.value) ? "selected" : ""}>${esc(d.label)}</option>`).join("")}
        </select></label>
        <label>状态<select id="f-archive">
          <option value="未归档" ${state.archive !== "已归档" ? "selected" : ""}>在职</option>
          <option value="已归档" ${state.archive === "已归档" ? "selected" : ""}>已归档</option>
        </select></label>
        <div class="filter-actions">
          <button type="button" class="btn primary" id="btn-search">查询</button>
          <button type="button" class="btn ghost" id="btn-reset">重置</button>
          <button type="button" class="btn success" id="btn-new">＋ 新建员工</button>
        </div>
      </div>
      <div id="table-wrap"><div class="loading">加载中…</div></div>
    </div>`;

  const wrap = container.querySelector("#table-wrap");
  let currentItems = [];

  const load = async () => {
    wrap.innerHTML = '<div class="loading">加载中…</div>';
    try {
      const data = await request("GET", "/employees", {
        query: {
          employee_no: state.employee_no,
          name: state.name,
          department_id: state.department_id,
          archive: state.archive,
          page: state.page,
          page_size: 10,
        },
      });
      currentItems = data.items;
      const rows = data.items.map((item) => `
        <tr>
          <td>${item.id}</td>
          <td>${esc(item.employee_no)}</td>
          <td>${esc(item.name)}</td>
          <td>${esc(item.position || "-")}</td>
          <td>${esc(item.department)}</td>
          <td>${esc(item.role)}</td>
          <td>${item.achieve === "已归档" ? '<span class="tag muted">已归档</span>' : '<span class="tag ok">在职</span>'}</td>
          <td class="ops">
            <button type="button" class="btn mini" data-act="edit" data-id="${item.id}">编辑</button>
            ${item.achieve === "已归档" ? "" : `<button type="button" class="btn mini danger" data-act="archive" data-id="${item.id}">归档</button>`}
          </td>
        </tr>`).join("");

      wrap.innerHTML = `
        <table class="table">
          <thead><tr><th>ID</th><th>工号</th><th>姓名</th><th>岗位</th><th>部门</th><th>角色</th><th>状态</th><th>操作</th></tr></thead>
          <tbody>${rows || emptyRow(8)}</tbody>
        </table>
        ${pagerHtml(data.total, data.page, data.page_size)}`;

      bindPager(wrap, (page) => { state.page = page; load(); });

      wrap.querySelectorAll("[data-act='edit']").forEach((button) => {
        button.addEventListener("click", () => {
          const item = currentItems.find((row) => row.id === Number(button.dataset.id));
          if (!item) return;
          openModal({
            title: `编辑员工 · ${item.name}`,
            submitText: "保存修改",
            body:
              field("姓名", "name", { value: item.name }) +
              field("岗位", "position", { value: item.position || "", required: false }) +
              field("部门", "department_id", { options: departments, value: item.department_id }) +
              field("角色", "role_id", { options: roles, value: item.role_id }),
            onSubmit: async (form) => {
              await request("PATCH", `/employees/${item.id}`, {
                body: {
                  name: String(form.get("name")).trim(),
                  position: String(form.get("position") || "").trim() || null,
                  department_id: Number(form.get("department_id")),
                  role_id: Number(form.get("role_id")),
                },
              });
              toast("员工信息已更新", "success");
              load();
            },
          });
        });
      });

      wrap.querySelectorAll("[data-act='archive']").forEach((button) => {
        button.addEventListener("click", async () => {
          const item = currentItems.find((row) => row.id === Number(button.dataset.id));
          if (!item || !confirmAction(`确认归档员工「${item.name}」？归档后仍可追溯历史薪资与考勤。`)) return;
          try {
            await request("DELETE", `/employees/${item.id}`);
            toast("员工已归档", "success");
            load();
          } catch (error) {
            toast(error.message, "error");
          }
        });
      });
    } catch (error) {
      wrap.innerHTML = `<div class="error">${esc(error.message)}</div>`;
    }
  };

  container.querySelector("#btn-search").addEventListener("click", () => {
    state.employee_no = container.querySelector("#f-no").value.trim();
    state.name = container.querySelector("#f-name").value.trim();
    state.department_id = container.querySelector("#f-dept").value;
    state.archive = container.querySelector("#f-archive").value;
    state.page = 1;
    load();
  });

  container.querySelector("#btn-reset").addEventListener("click", () => {
    Object.assign(state, { page: 1, employee_no: "", name: "", department_id: "", archive: "未归档" });
    renderEmployees(container);
  });

  container.querySelector("#btn-new").addEventListener("click", () => {
    openModal({
      title: "新建员工档案",
      submitText: "创建",
      body:
        field("工号", "employee_no", { placeholder: "如 0009000009" }) +
        field("姓名", "name") +
        field("岗位", "position", { required: false }) +
        field("部门", "department_id", { options: departments }) +
        field("角色", "role_id", { options: roles }),
      onSubmit: async (form) => {
        await request("POST", "/employees", {
          body: {
            employee_no: String(form.get("employee_no")).trim(),
            name: String(form.get("name")).trim(),
            position: String(form.get("position") || "").trim() || null,
            department_id: Number(form.get("department_id")),
            role_id: Number(form.get("role_id")),
          },
        });
        toast("员工创建成功", "success");
        state.archive = "未归档";
        state.page = 1;
        load();
      },
    });
  });

  await load();
}

/* =========================================================
 * 角色管理
 * =======================================================*/
async function renderRoles(container) {
  const state = ui.roles;

  container.innerHTML = `
    <div class="card">
      <div class="card-head">
        <h3>角色列表</h3>
        <button type="button" class="btn success" id="btn-new">＋ 新建角色</button>
      </div>
      <div id="table-wrap"><div class="loading">加载中…</div></div>
    </div>`;

  const wrap = container.querySelector("#table-wrap");
  let currentItems = [];

  const load = async () => {
    wrap.innerHTML = '<div class="loading">加载中…</div>';
    try {
      const data = await request("GET", "/roles", { query: { page: state.page, page_size: 10 } });
      currentItems = data.items;
      const rows = data.items.map((item) => `
        <tr>
          <td>${item.id}</td>
          <td>${esc(item.name)}</td>
          <td>${item.member_count}</td>
          <td class="ops">
            <button type="button" class="btn mini" data-act="rename" data-id="${item.id}">改名</button>
            <button type="button" class="btn mini danger" data-act="del" data-id="${item.id}">删除</button>
          </td>
        </tr>`).join("");

      wrap.innerHTML = `
        <table class="table">
          <thead><tr><th>ID</th><th>角色名称</th><th>在职人数</th><th>操作</th></tr></thead>
          <tbody>${rows || emptyRow(4)}</tbody>
        </table>
        ${pagerHtml(data.total, state.page, 10)}`;

      bindPager(wrap, (page) => { state.page = page; load(); });

      wrap.querySelectorAll("[data-act='rename']").forEach((button) => {
        button.addEventListener("click", () => {
          const item = currentItems.find((row) => row.id === Number(button.dataset.id));
          if (!item) return;
          openModal({
            title: `修改角色名称 · ${item.name}`,
            submitText: "保存",
            body: field("角色名称", "name", { value: item.name }),
            onSubmit: async (form) => {
              await request("PATCH", `/roles/${item.id}`, { body: { name: String(form.get("name")).trim() } });
              toast("角色名称已修改", "success");
              load();
            },
          });
        });
      });

      wrap.querySelectorAll("[data-act='del']").forEach((button) => {
        button.addEventListener("click", async () => {
          const item = currentItems.find((row) => row.id === Number(button.dataset.id));
          if (!item || !confirmAction(`确认删除角色「${item.name}」？`)) return;
          try {
            await request("DELETE", `/roles/${item.id}`);
            toast("角色已删除", "success");
            load();
          } catch (error) {
            toast(error.message, "error");
          }
        });
      });
    } catch (error) {
      wrap.innerHTML = `<div class="error">${esc(error.message)}</div>`;
    }
  };

  container.querySelector("#btn-new").addEventListener("click", () => {
    openModal({
      title: "新建角色",
      submitText: "创建",
      body: field("角色名称", "name", { placeholder: "不超过 20 字" }),
      onSubmit: async (form) => {
        await request("POST", "/roles", { body: { name: String(form.get("name")).trim() } });
        toast("角色创建成功", "success");
        state.page = 1;
        load();
      },
    });
  });

  await load();
}

/* =========================================================
 * 部门管理
 * =======================================================*/
async function renderDepartments(container) {
  const state = ui.departments;

  container.innerHTML = `
    <div class="card">
      <div class="card-head">
        <h3>部门列表</h3>
        <button type="button" class="btn success" id="btn-new">＋ 新建部门</button>
      </div>
      <div id="table-wrap"><div class="loading">加载中…</div></div>
    </div>
    <div id="detail-wrap"></div>`;

  const wrap = container.querySelector("#table-wrap");
  const detailWrap = container.querySelector("#detail-wrap");
  let currentItems = [];

  const loadDetail = async () => {
    if (!state.detailId) { detailWrap.innerHTML = ""; return; }
    detailWrap.innerHTML = `
      <div class="card">
        <div class="card-head">
          <h3>部门详情</h3>
          <div class="filter-actions">
            <input type="month" id="d-month" value="${esc(state.detailMonth)}" style="height:34px;padding:0 10px;border:1px solid var(--line);border-radius:8px;">
            <button type="button" class="btn primary" id="d-refresh">查询</button>
            <button type="button" class="btn ghost" id="d-close">关闭</button>
          </div>
        </div>
        <div id="d-body"><div class="loading">加载中…</div></div>
      </div>`;

    detailWrap.querySelector("#d-close").addEventListener("click", () => { state.detailId = null; detailWrap.innerHTML = ""; });
    const refresh = async () => {
      const body = detailWrap.querySelector("#d-body");
      body.innerHTML = '<div class="loading">加载中…</div>';
      try {
        const info = await request("GET", `/departments/${state.detailId}`, { query: { month: state.detailMonth } });
        body.innerHTML = `
          <div class="detail-grid">
            <div class="detail-item"><div class="k">部门</div><div class="v">${esc(info.name)}</div></div>
            <div class="detail-item"><div class="k">在职人数</div><div class="v">${info.headcount}</div></div>
            <div class="detail-item"><div class="k">${esc(state.detailMonth)} 薪资总额</div><div class="v">${money(info.salary_total)}</div></div>
            <div class="detail-item"><div class="k">考勤异常人数</div><div class="v">${info.anomaly_employees}</div></div>
          </div>`;
      } catch (error) {
        body.innerHTML = `<div class="error">${esc(error.message)}</div>`;
      }
    };
    detailWrap.querySelector("#d-refresh").addEventListener("click", () => {
      state.detailMonth = detailWrap.querySelector("#d-month").value || thisMonth();
      refresh();
    });
    await refresh();
  };

  const load = async () => {
    wrap.innerHTML = '<div class="loading">加载中…</div>';
    try {
      const data = await request("GET", "/departments", { query: { page: state.page, page_size: 10 } });
      currentItems = data.items;
      const rows = data.items.map((item) => `
        <tr>
          <td>${item.id}</td>
          <td>${esc(item.name)}</td>
          <td>${item.headcount}</td>
          <td class="ops">
            <button type="button" class="btn mini" data-act="detail" data-id="${item.id}">详情</button>
            <button type="button" class="btn mini" data-act="rename" data-id="${item.id}">改名</button>
            <button type="button" class="btn mini danger" data-act="del" data-id="${item.id}">删除</button>
          </td>
        </tr>`).join("");

      wrap.innerHTML = `
        <table class="table">
          <thead><tr><th>ID</th><th>部门名称</th><th>在职人数</th><th>操作</th></tr></thead>
          <tbody>${rows || emptyRow(4)}</tbody>
        </table>
        ${pagerHtml(data.total, state.page, 10)}`;

      bindPager(wrap, (page) => { state.page = page; load(); });

      wrap.querySelectorAll("[data-act='detail']").forEach((button) => {
        button.addEventListener("click", async () => {
          state.detailId = Number(button.dataset.id);
          await loadDetail();
        });
      });

      wrap.querySelectorAll("[data-act='rename']").forEach((button) => {
        button.addEventListener("click", () => {
          const item = currentItems.find((row) => row.id === Number(button.dataset.id));
          if (!item) return;
          openModal({
            title: `部门改名 · ${item.name}`,
            body: field("部门名称", "name", { value: item.name }),
            onSubmit: async (form) => {
              await request("PATCH", `/departments/${item.id}`, { body: { name: String(form.get("name")).trim() } });
              toast("部门名称已修改", "success");
              load();
            },
          });
        });
      });

      wrap.querySelectorAll("[data-act='del']").forEach((button) => {
        button.addEventListener("click", async () => {
          const item = currentItems.find((row) => row.id === Number(button.dataset.id));
          if (!item || !confirmAction(`确认删除部门「${item.name}」？仍有在职员工的部门不能删除。`)) return;
          try {
            await request("DELETE", `/departments/${item.id}`);
            toast("部门已删除", "success");
            if (state.detailId === item.id) { state.detailId = null; detailWrap.innerHTML = ""; }
            load();
          } catch (error) {
            toast(error.message, "error");
          }
        });
      });
    } catch (error) {
      wrap.innerHTML = `<div class="error">${esc(error.message)}</div>`;
    }
  };

  container.querySelector("#btn-new").addEventListener("click", () => {
    openModal({
      title: "新建部门",
      submitText: "创建",
      body: field("部门名称", "name"),
      onSubmit: async (form) => {
        await request("POST", "/departments", { body: { name: String(form.get("name")).trim() } });
        toast("部门创建成功", "success");
        state.page = 1;
        load();
      },
    });
  });

  await load();
  await loadDetail();
}

/* =========================================================
 * 薪资管理
 * =======================================================*/
async function renderSalaries(container) {
  const state = ui.salaries;
  const departments = await loadDepartmentOptions().catch(() => []);

  container.innerHTML = `
    <div class="card">
      <div class="filters">
        <label>员工ID<input id="f-emp" type="number" min="1" value="${esc(state.employee_id)}"></label>
        <label>部门<select id="f-dept">
          <option value="">全部</option>
          ${departments.map((d) => `<option value="${esc(d.value)}" ${String(state.department_id) === String(d.value) ? "selected" : ""}>${esc(d.label)}</option>`).join("")}
        </select></label>
        <label>月份<input id="f-month" type="month" value="${esc(state.month)}"></label>
        <label>金额下限<input id="f-min" type="number" min="0" value="${esc(state.min_amount)}"></label>
        <label>金额上限<input id="f-max" type="number" min="0" value="${esc(state.max_amount)}"></label>
        <div class="filter-actions">
          <button type="button" class="btn primary" id="btn-search">查询</button>
          <button type="button" class="btn ghost" id="btn-reset">重置</button>
          <button type="button" class="btn success" id="btn-new">＋ 录入薪资</button>
        </div>
      </div>
      <div id="table-wrap"><div class="loading">加载中…</div></div>
    </div>`;

  const wrap = container.querySelector("#table-wrap");
  let currentItems = [];

  const load = async () => {
    wrap.innerHTML = '<div class="loading">加载中…</div>';
    try {
      const data = await request("GET", "/salaries", {
        query: {
          employee_id: state.employee_id,
          department_id: state.department_id,
          month: state.month,
          min_amount: state.min_amount,
          max_amount: state.max_amount,
          page: state.page,
          page_size: 10,
        },
      });
      currentItems = data.items;
      const rows = data.items.map((item) => `
        <tr>
          <td>${item.id}</td>
          <td>${item.employee_id}</td>
          <td>${item.department_id}</td>
          <td>${esc(item.month)}</td>
          <td>${money(item.monthly_amount)}</td>
          <td class="ops">
            <button type="button" class="btn mini" data-act="edit" data-id="${item.id}">改金额</button>
            <button type="button" class="btn mini danger" data-act="del" data-id="${item.id}">删除</button>
          </td>
        </tr>`).join("");

      wrap.innerHTML = `
        <div class="hint" style="margin-bottom:10px;">命中 ${data.total} 条，金额合计 <b>${money(data.total_amount)}</b></div>
        <table class="table">
          <thead><tr><th>ID</th><th>员工ID</th><th>部门ID</th><th>月份</th><th>月薪</th><th>操作</th></tr></thead>
          <tbody>${rows || emptyRow(6)}</tbody>
        </table>
        ${pagerHtml(data.total, data.page, data.page_size)}`;

      bindPager(wrap, (page) => { state.page = page; load(); });

      wrap.querySelectorAll("[data-act='edit']").forEach((button) => {
        button.addEventListener("click", () => {
          const item = currentItems.find((row) => row.id === Number(button.dataset.id));
          if (!item) return;
          openModal({
            title: `更正薪资金额 · 记录 ${item.id}`,
            body: field("月薪（元）", "amount", { type: "number", min: 0, value: item.monthly_amount }),
            onSubmit: async (form) => {
              await request("PATCH", `/salaries/${item.id}`, { body: { amount: Number(form.get("amount")) } });
              toast("金额已更正", "success");
              load();
            },
          });
        });
      });

      wrap.querySelectorAll("[data-act='del']").forEach((button) => {
        button.addEventListener("click", async () => {
          const item = currentItems.find((row) => row.id === Number(button.dataset.id));
          if (!item || !confirmAction(`确认删除员工 ${item.employee_id} 在 ${item.month} 的薪资记录？`)) return;
          try {
            await request("DELETE", `/salaries/${item.id}`);
            toast("薪资记录已删除", "success");
            load();
          } catch (error) {
            toast(error.message, "error");
          }
        });
      });
    } catch (error) {
      wrap.innerHTML = `<div class="error">${esc(error.message)}</div>`;
    }
  };

  const readFilters = () => {
    state.employee_id = container.querySelector("#f-emp").value;
    state.department_id = container.querySelector("#f-dept").value;
    state.month = container.querySelector("#f-month").value;
    state.min_amount = container.querySelector("#f-min").value;
    state.max_amount = container.querySelector("#f-max").value;
    state.page = 1;
  };

  container.querySelector("#btn-search").addEventListener("click", () => { readFilters(); load(); });
  container.querySelector("#btn-reset").addEventListener("click", () => {
    Object.assign(state, { page: 1, employee_id: "", department_id: "", month: "", min_amount: "", max_amount: "" });
    renderSalaries(container);
  });

  container.querySelector("#btn-new").addEventListener("click", async () => {
    const employees = await loadEmployeeOptions().catch(() => []);
    openModal({
      title: "录入薪资",
      submitText: "录入",
      body:
        field("员工", "employee_id", { options: employees }) +
        field("月份", "month", { type: "month", value: thisMonth() }) +
        field("月薪（元）", "amount", { type: "number", min: 0 }),
      onSubmit: async (form) => {
        await request("POST", "/salaries", {
          body: {
            employee_id: Number(form.get("employee_id")),
            month: String(form.get("month")),
            amount: Number(form.get("amount")),
          },
        });
        toast("薪资录入成功", "success");
        load();
      },
    });
  });

  await load();
}

/* =========================================================
 * 考勤管理
 * =======================================================*/
async function renderAttendance(container) {
  const state = ui.attendance;
  const departments = await loadDepartmentOptions().catch(() => []);
  const statusOptions = [
    { value: "正常", label: "正常" },
    { value: "迟到", label: "迟到" },
    { value: "缺勤", label: "缺勤" },
  ];

  container.innerHTML = `
    <div class="card">
      <div class="filters">
        <label>员工ID<input id="f-emp" type="number" min="1" value="${esc(state.employee_id)}"></label>
        <label>部门<select id="f-dept">
          <option value="">全部</option>
          ${departments.map((d) => `<option value="${esc(d.value)}" ${String(state.department_id) === String(d.value) ? "selected" : ""}>${esc(d.label)}</option>`).join("")}
        </select></label>
        <label>起始日期<input id="f-from" type="date" value="${esc(datePart(state.date_from) === "-" ? "" : datePart(state.date_from))}"></label>
        <label>结束日期<input id="f-to" type="date" value="${esc(datePart(state.date_to) === "-" ? "" : datePart(state.date_to))}"></label>
        <label>状态<select id="f-status">
          <option value="">全部</option>
          ${statusOptions.map((s) => `<option value="${esc(s.value)}" ${state.status === s.value ? "selected" : ""}>${esc(s.label)}</option>`).join("")}
        </select></label>
        <div class="filter-actions">
          <button type="button" class="btn primary" id="btn-search">查询</button>
          <button type="button" class="btn ghost" id="btn-reset">重置</button>
          <button type="button" class="btn success" id="btn-new">＋ 录入考勤</button>
        </div>
      </div>
      <div id="table-wrap"><div class="loading">加载中…</div></div>
    </div>`;

  const wrap = container.querySelector("#table-wrap");
  let currentItems = [];

  const load = async () => {
    wrap.innerHTML = '<div class="loading">加载中…</div>';
    try {
      const data = await request("GET", "/attendance-records", {
        query: {
          employee_id: state.employee_id,
          department_id: state.department_id,
          date_from: state.date_from,
          date_to: state.date_to,
          status: state.status,
          page: state.page,
          page_size: 10,
        },
      });
      currentItems = data.items;
      const rows = data.items.map((item) => `
        <tr>
          <td>${item.id}</td>
          <td>${item.employee_id}</td>
          <td>${item.department_id}</td>
          <td>${datePart(item.date)}</td>
          <td>${statusTag(item.status)}</td>
          <td class="ops">
            <button type="button" class="btn mini" data-act="edit" data-id="${item.id}">改状态</button>
            <button type="button" class="btn mini danger" data-act="del" data-id="${item.id}">删除</button>
          </td>
        </tr>`).join("");

      wrap.innerHTML = `
        <table class="table">
          <thead><tr><th>ID</th><th>员工ID</th><th>部门ID</th><th>日期</th><th>状态</th><th>操作</th></tr></thead>
          <tbody>${rows || emptyRow(6)}</tbody>
        </table>
        ${pagerHtml(data.total, data.page, data.page_size)}`;

      bindPager(wrap, (page) => { state.page = page; load(); });

      wrap.querySelectorAll("[data-act='edit']").forEach((button) => {
        button.addEventListener("click", () => {
          const item = currentItems.find((row) => row.id === Number(button.dataset.id));
          if (!item) return;
          openModal({
            title: `更正考勤状态 · 记录 ${item.id}`,
            body: field("考勤状态", "status", { options: statusOptions, value: item.status }),
            onSubmit: async (form) => {
              await request("PATCH", `/attendance-records/${item.id}`, { body: { status: String(form.get("status")) } });
              toast("考勤状态已更正", "success");
              load();
            },
          });
        });
      });

      wrap.querySelectorAll("[data-act='del']").forEach((button) => {
        button.addEventListener("click", async () => {
          const item = currentItems.find((row) => row.id === Number(button.dataset.id));
          if (!item || !confirmAction(`确认删除员工 ${item.employee_id} 在 ${datePart(item.date)} 的考勤记录？`)) return;
          try {
            await request("DELETE", `/attendance-records/${item.id}`);
            toast("考勤记录已删除", "success");
            load();
          } catch (error) {
            toast(error.message, "error");
          }
        });
      });
    } catch (error) {
      wrap.innerHTML = `<div class="error">${esc(error.message)}</div>`;
    }
  };

  container.querySelector("#btn-search").addEventListener("click", () => {
    state.employee_id = container.querySelector("#f-emp").value;
    state.department_id = container.querySelector("#f-dept").value;
    state.date_from = container.querySelector("#f-from").value;
    state.date_to = container.querySelector("#f-to").value;
    state.status = container.querySelector("#f-status").value;
    state.page = 1;
    load();
  });

  container.querySelector("#btn-reset").addEventListener("click", () => {
    Object.assign(state, { page: 1, employee_id: "", department_id: "", date_from: "", date_to: "", status: "" });
    renderAttendance(container);
  });

  container.querySelector("#btn-new").addEventListener("click", async () => {
    const employees = await loadEmployeeOptions().catch(() => []);
    openModal({
      title: "录入考勤",
      submitText: "录入",
      body:
        field("员工", "employee_id", { options: employees }) +
        field("日期", "date", { type: "date", value: today() }) +
        field("考勤状态", "status", { options: statusOptions }),
      onSubmit: async (form) => {
        await request("POST", "/attendance-records", {
          body: {
            employee_id: Number(form.get("employee_id")),
            date: String(form.get("date")),
            status: String(form.get("status")),
          },
        });
        toast("考勤录入成功", "success");
        load();
      },
    });
  });

  await load();
}

/* =========================================================
 * 报表看板
 * =======================================================*/
async function renderReports(container) {
  const state = ui.reports;
  const departments = await loadDepartmentOptions().catch(() => []);
  if (!state.deptId && departments.length) state.deptId = departments[0].value;

  container.innerHTML = `
    <div class="card">
      <div class="card-head">
        <h3>人事概览</h3>
        <div class="filter-actions">
          <input type="month" id="r-month" value="${esc(state.month)}" style="height:34px;padding:0 10px;border:1px solid var(--line);border-radius:8px;">
          <button type="button" class="btn primary" id="r-refresh">刷新</button>
        </div>
      </div>
      <div class="stats" id="overview"><div class="loading">加载中…</div></div>
    </div>

    <div class="card">
      <div class="card-head"><h3>部门人数分布</h3></div>
      <div id="headcount"><div class="loading">加载中…</div></div>
    </div>

    <div class="card">
      <div class="card-head"><h3>部门人力成本</h3></div>
      <div id="salary"><div class="loading">加载中…</div></div>
    </div>

    <div class="card">
      <div class="card-head">
        <h3>考勤统计</h3>
        <div class="filter-actions">
          <select id="r-dept" style="height:34px;padding:0 10px;border:1px solid var(--line);border-radius:8px;">
            ${departments.map((d) => `<option value="${esc(d.value)}" ${String(state.deptId) === String(d.value) ? "selected" : ""}>${esc(d.label)}</option>`).join("")}
          </select>
          <input type="month" id="r-month2" value="${esc(state.month2)}" style="height:34px;padding:0 10px;border:1px solid var(--line);border-radius:8px;">
          <button type="button" class="btn primary" id="r-att">查询</button>
        </div>
      </div>
      <div id="attendance"><div class="hint">选择部门与月份后点击查询。</div></div>
    </div>`;

  const overviewBox = container.querySelector("#overview");
  const headcountBox = container.querySelector("#headcount");
  const salaryBox = container.querySelector("#salary");
  const attendanceBox = container.querySelector("#attendance");

  const loadOverview = async () => {
    overviewBox.innerHTML = '<div class="loading">加载中…</div>';
    try {
      const data = await request("GET", "/reports/overview", { query: { month: state.month } });
      overviewBox.innerHTML = `
        <div class="stat"><div class="label">员工总数</div><div class="value">${data.headcount}</div></div>
        <div class="stat"><div class="label">部门数量</div><div class="value">${data.department_count}</div></div>
        <div class="stat"><div class="label">${esc(state.month)} 薪资总额</div><div class="value">${money(data.salary_total)}</div></div>
        <div class="stat"><div class="label">考勤异常人数</div><div class="value">${data.anomaly_employees}</div></div>`;
    } catch (error) {
      overviewBox.innerHTML = `<div class="error">${esc(error.message)}</div>`;
    }
  };

  const loadHeadcount = async () => {
    headcountBox.innerHTML = '<div class="loading">加载中…</div>';
    try {
      const data = await request("GET", "/reports/department-headcount");
      const rows = data.items.map((item) => `
        <tr><td>${item.department_id}</td><td>${esc(item.name)}</td><td>${item.headcount}</td></tr>`).join("");
      headcountBox.innerHTML = `
        <table class="table">
          <thead><tr><th>部门ID</th><th>部门</th><th>在职人数</th></tr></thead>
          <tbody>${rows || emptyRow(3)}</tbody>
        </table>`;
    } catch (error) {
      headcountBox.innerHTML = `<div class="error">${esc(error.message)}</div>`;
    }
  };

  const loadSalary = async () => {
    salaryBox.innerHTML = '<div class="loading">加载中…</div>';
    try {
      const data = await request("GET", "/reports/salary-by-department", { query: { month: state.month } });
      const rows = data.items.map((item) => `
        <tr>
          <td>${item.department_id}</td>
          <td>${esc(item.name)}</td>
          <td>${item.headcount}</td>
          <td>${money(item.total_amount)}</td>
          <td>${money(item.avg_amount)}</td>
        </tr>`).join("");
      salaryBox.innerHTML = `
        <table class="table">
          <thead><tr><th>部门ID</th><th>部门</th><th>人数</th><th>薪资总额</th><th>人均</th></tr></thead>
          <tbody>${rows || emptyRow(5)}</tbody>
        </table>`;
    } catch (error) {
      salaryBox.innerHTML = `<div class="error">${esc(error.message)}</div>`;
    }
  };

  const loadAttendance = async () => {
    if (!state.deptId) {
      attendanceBox.innerHTML = '<div class="hint">请先创建部门。</div>';
      return;
    }
    attendanceBox.innerHTML = '<div class="loading">加载中…</div>';
    try {
      const [anomalies, monthly] = await Promise.all([
        request("GET", "/reports/attendance-anomalies", {
          query: { department_id: state.deptId, month: state.month2, page: 1, page_size: 50 },
        }),
        request("GET", "/reports/attendance-monthly", {
          query: { department_id: state.deptId, month: state.month2 },
        }),
      ]);

      const rows = anomalies.items.map((item) => `
        <tr><td>${datePart(item.date)}</td><td>${item.employee_id}</td><td>${statusTag(item.status)}</td></tr>`).join("");

      attendanceBox.innerHTML = `
        <div class="stats" style="margin-bottom:14px;">
          <div class="stat"><div class="label">考勤记录</div><div class="value">${monthly.total_records}</div></div>
          <div class="stat"><div class="label">正常</div><div class="value">${monthly.normal}</div></div>
          <div class="stat"><div class="label">迟到</div><div class="value">${monthly.late}</div></div>
          <div class="stat"><div class="label">缺勤</div><div class="value">${monthly.absent}</div></div>
          <div class="stat"><div class="label">异常记录</div><div class="value">${monthly.anomaly_count}</div></div>
          <div class="stat"><div class="label">异常率</div><div class="value">${(monthly.anomaly_rate * 100).toFixed(2)}%</div></div>
        </div>
        <div class="hint" style="margin-bottom:10px;">异常明细：${anomalies.record_count} 条记录，去重 ${anomalies.employee_count} 人</div>
        <table class="table">
          <thead><tr><th>日期</th><th>员工ID</th><th>状态</th></tr></thead>
          <tbody>${rows || emptyRow(3)}</tbody>
        </table>`;
    } catch (error) {
      attendanceBox.innerHTML = `<div class="error">${esc(error.message)}</div>`;
    }
  };

  container.querySelector("#r-refresh").addEventListener("click", () => {
    state.month = container.querySelector("#r-month").value || thisMonth();
    loadOverview();
    loadSalary();
  });

  container.querySelector("#r-att").addEventListener("click", () => {
    state.deptId = container.querySelector("#r-dept").value;
    state.month2 = container.querySelector("#r-month2").value || thisMonth();
    loadAttendance();
  });

  await Promise.all([loadOverview(), loadHeadcount(), loadSalary(), loadAttendance()]);
}

/* =========================================================
 * 导航与启动
 * =======================================================*/
const VIEWS = {
  employees: { title: "员工管理", desc: "员工档案的建档、查询、更新与软归档", render: renderEmployees },
  roles: { title: "角色管理", desc: "业务角色的维护与分配校验", render: renderRoles },
  departments: { title: "部门管理", desc: "部门维护，以及部门维度的薪资与考勤摘要", render: renderDepartments },
  salaries: { title: "薪资管理", desc: "月度薪资的录入、查询、更正、删除与汇总", render: renderSalaries },
  attendance: { title: "考勤管理", desc: "考勤录入、明细查询、状态更正与删除", render: renderAttendance },
  reports: { title: "报表看板", desc: "人事概览、部门分布、人力成本与考勤统计", render: renderReports },
};

async function show(viewName) {
  const meta = VIEWS[viewName];
  if (!meta) return;

  document.querySelectorAll("#nav button").forEach((button) => {
    button.classList.toggle("active", button.dataset.view === viewName);
  });
  document.getElementById("page-title").textContent = meta.title;
  document.getElementById("page-desc").textContent = meta.desc;

  const container = document.getElementById("view");
  container.innerHTML = '<div class="loading">加载中…</div>';
  try {
    await meta.render(container);
  } catch (error) {
    container.innerHTML = `<div class="error">${esc(error.message)}</div>`;
  }
}

document.querySelectorAll("#nav button").forEach((button) => {
  button.addEventListener("click", () => show(button.dataset.view));
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") closeModal();
});

show("employees");
