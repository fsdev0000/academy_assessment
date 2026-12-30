const find = selector => document.querySelector(selector);
const form = find('form');
const message = find('#message');
const section = find('section');
const rows = find('tbody');
const logout = find('#logout');
const retry = find('#retry');
const date = new Intl.DateTimeFormat('en-GB', {dateStyle: 'medium', timeZone: 'UTC'});

function showOverview({manager, assessments}) {
  logout.hidden = false;
  find('#context').textContent = manager.team + ' · Managed by ' + manager.name;
  message.textContent = assessments.length ? '' : 'No completed assessments yet.';
  find('#count').textContent = assessments.length;
  for (const item of assessments) {
    const row = rows.insertRow();
    row.insertCell().textContent = item.employee;
    row.insertCell().textContent = item.assessment;
    row.insertCell().textContent = date.format(new Date(item.completedOn));
    const badge = document.createElement('span');
    badge.textContent = item.status;
    row.insertCell().append(badge);
  }
  section.hidden = !assessments.length;
}

async function request(action = 'assessments', body) {
  section.hidden = form.hidden = retry.hidden = logout.hidden = true;
  rows.replaceChildren();
  find('#context').textContent = '';
  message.textContent = action === 'logout' ? 'Signing out…' : 'Loading assessments…';
  try {
    const response = await fetch('/api/' + action, body && {
      method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)
    });
    if (response.status === 401 || action === 'logout' && response.ok) {
      message.textContent = action === 'login' ? 'Invalid access code. Please try again.' : '';
      form.hidden = false;
      find('#code').focus();
    } else if (response.status === 403) {
      message.textContent = 'Only managers can view team assessments.';
      logout.hidden = false;
    } else if (!response.ok) {
      throw new Error('Request failed');
    } else if (action === 'login') {
      return request();
    } else {
      showOverview(await response.json());
    }
  } catch {
    const signingOut = action === 'logout';
    message.textContent = signingOut ? 'Sign-out failed. Please retry.' : 'Unable to load assessments. Check the local server.';
    retry.hidden = false;
    retry.onclick = () => signingOut ? request('logout', {}) : request();
  }
}

form.onsubmit = event => {
  event.preventDefault();
  request('login', {code: find('#code').value});
  form.reset();
};
logout.onclick = () => request('logout', {});
request();
