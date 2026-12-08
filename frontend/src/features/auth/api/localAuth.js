const USERS_STORAGE_KEY = 'carebuddy_local_users_v1';
const SESSION_STORAGE_KEY = 'carebuddy_local_session_v1';

function normalizeEmail(email) {
  return email.trim().toLowerCase();
}

function normalizePhone(phone) {
  return phone.replace(/[\s\-().]+/g, '').trim();
}

async function hashPassword(password) {
  if (window.crypto?.subtle) {
    const encoded = new globalThis.TextEncoder().encode(password);
    const buffer = await window.crypto.subtle.digest('SHA-256', encoded);
    return Array.from(new Uint8Array(buffer))
      .map((byte) => byte.toString(16).padStart(2, '0'))
      .join('');
  }
  return globalThis.btoa(unescape(encodeURIComponent(password)));
}

function readStoredUsers() {
  try {
    const raw = window.localStorage.getItem(USERS_STORAGE_KEY);
    const parsed = raw ? JSON.parse(raw) : [];
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function writeStoredUsers(users) {
  window.localStorage.setItem(USERS_STORAGE_KEY, JSON.stringify(users));
}

function setActiveSession(userId) {
  window.localStorage.setItem(SESSION_STORAGE_KEY, JSON.stringify({ userId }));
}

function buildSessionPayload(record) {
  const user = {
    id: record.id,
    full_name: record.full_name,
    email: record.email,
    phone: record.phone,
  };
  const profiles = record.profiles?.length
    ? record.profiles
    : [
      {
        id: `profile_${record.id}`,
        full_name: record.full_name,
        relationship_label: 'Self',
      },
    ];
  return { user, profiles };
}

export async function registerLocalUser({ fullName, email, phone, password }) {
  const cleanName = fullName.trim();
  const cleanEmail = normalizeEmail(email);
  const cleanPhone = normalizePhone(phone);

  if (!cleanName) {
    throw new Error('Please enter your full name.');
  }
  if (!cleanEmail || !cleanEmail.includes('@')) {
    throw new Error('Please enter a valid email address.');
  }
  if (!cleanPhone || cleanPhone.length < 10) {
    throw new Error('Please enter a valid phone number.');
  }
  if (!password || password.length < 6) {
    throw new Error('Password must be at least 6 characters.');
  }

  const users = readStoredUsers();
  const duplicate = users.find(
    (u) => normalizeEmail(u.email) === cleanEmail || normalizePhone(u.phone) === cleanPhone,
  );
  if (duplicate) {
    throw new Error('An account with this email or phone number already exists. Please log in.');
  }

  const id = window.crypto?.randomUUID ? window.crypto.randomUUID() : `user_${Date.now()}`;
  const passwordHash = await hashPassword(password);

  const newUser = {
    id,
    full_name: cleanName,
    email: cleanEmail,
    phone: cleanPhone,
    password_hash: passwordHash,
    profiles: [
      {
        id: `profile_${id}`,
        full_name: cleanName,
        relationship_label: 'Self',
      },
    ],
    created_at: new Date().toISOString(),
  };

  writeStoredUsers([...users, newUser]);
  setActiveSession(newUser.id);
  return buildSessionPayload(newUser);
}

export async function loginLocalUser({ identifier, password }) {
  const rawIdentifier = identifier.trim();
  if (!rawIdentifier || !password) {
    throw new Error('Please enter your email or phone number and password.');
  }

  const cleanEmail = normalizeEmail(rawIdentifier);
  const cleanPhone = normalizePhone(rawIdentifier);
  const passwordHash = await hashPassword(password);

  const users = readStoredUsers();
  const matched = users.find(
    (u) => normalizeEmail(u.email) === cleanEmail || normalizePhone(u.phone) === cleanPhone,
  );

  if (!matched || matched.password_hash !== passwordHash) {
    throw new Error('Invalid email/phone number or password.');
  }

  setActiveSession(matched.id);
  return buildSessionPayload(matched);
}

export function getActiveLocalSession() {
  try {
    const raw = window.localStorage.getItem(SESSION_STORAGE_KEY);
    if (!raw) return null;
    const { userId } = JSON.parse(raw);
    if (!userId) return null;

    const users = readStoredUsers();
    const matched = users.find((u) => u.id === userId);
    if (!matched) {
      window.localStorage.removeItem(SESSION_STORAGE_KEY);
      return null;
    }
    return buildSessionPayload(matched);
  } catch {
    return null;
  }
}

export function logoutLocalUser() {
  window.localStorage.removeItem(SESSION_STORAGE_KEY);
}

export async function resetLocalPassword({ email, phone, newPassword }) {
  const cleanEmail = normalizeEmail(email);
  const cleanPhone = normalizePhone(phone);

  if (!cleanEmail || !cleanEmail.includes('@')) {
    throw new Error('Please enter your registered email address.');
  }
  if (!cleanPhone || cleanPhone.length < 7) {
    throw new Error('Please enter your registered phone number.');
  }
  if (!newPassword || newPassword.length < 6) {
    throw new Error('New password must be at least 6 characters.');
  }

  const users = readStoredUsers();
  const userIndex = users.findIndex(
    (u) => normalizeEmail(u.email) === cleanEmail && normalizePhone(u.phone) === cleanPhone,
  );

  if (userIndex === -1) {
    throw new Error('No account found matching both this email ID and phone number.');
  }

  const nextPasswordHash = await hashPassword(newPassword);
  const updatedUsers = [...users];
  updatedUsers[userIndex] = {
    ...updatedUsers[userIndex],
    password_hash: nextPasswordHash,
    updated_at: new Date().toISOString(),
  };

  writeStoredUsers(updatedUsers);
  return { email: updatedUsers[userIndex].email };
}
