CREATE INDEX IF NOT EXISTS contacts_owner_idx ON contacts(uid);
CREATE INDEX IF NOT EXISTS events_owner_idx ON events(uid);
CREATE INDEX IF NOT EXISTS meetings_owner_idx ON meetings(uid);
CREATE INDEX IF NOT EXISTS sessions_expiry_idx ON sessions(expires);
