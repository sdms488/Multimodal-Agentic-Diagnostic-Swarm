import { useState } from 'react';
import { useTheme } from '../context/ThemeContext';
import { getSettings, updateSettings } from '../services/api';
import { Button } from '../components/ui/button';
import { Card } from '../components/ui/card';

export default function Settings() {
  const { theme, toggleTheme } = useTheme();
  const [saving, setSaving] = useState(false);

  const handleSave = async () => {
    setSaving(true);
    try {
      await updateSettings({ theme });
    } catch {
      // ignore
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-foreground">Settings</h1>
        <p className="text-sm text-muted-foreground">Manage application preferences</p>
      </div>

      <Card className="p-6">
        <h3 className="text-sm font-semibold text-foreground">Appearance</h3>
        <p className="mt-1 text-xs text-muted-foreground">Customize the look and feel</p>

        <div className="mt-4 flex items-center justify-between rounded-lg border border-border p-4">
          <div>
            <div className="text-sm font-medium text-foreground">Dark Mode</div>
            <div className="text-xs text-muted-foreground">Switch between light and dark themes</div>
          </div>
          <Button variant="outline" size="sm" onClick={toggleTheme}>
            {theme === 'light' ? 'Enable Dark Mode' : 'Enable Light Mode'}
          </Button>
        </div>
      </Card>

      <Card className="p-6">
        <h3 className="text-sm font-semibold text-foreground">Notifications</h3>
        <p className="mt-1 text-xs text-muted-foreground">Configure alert preferences</p>
        <div className="mt-4 space-y-3">
          {['Critical alerts', 'Warning alerts', 'Diagnosis completion', 'Weekly reports'].map((item) => (
            <label key={item} className="flex items-center gap-3 text-sm text-foreground">
              <input type="checkbox" defaultChecked className="h-4 w-4 rounded border-border text-primary" />
              {item}
            </label>
          ))}
        </div>
      </Card>

      <div className="flex justify-end">
        <Button onClick={handleSave} disabled={saving}>
          {saving ? 'Saving...' : 'Save Preferences'}
        </Button>
      </div>
    </div>
  );
}
