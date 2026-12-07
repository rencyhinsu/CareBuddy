import { Link } from 'react-router-dom';

import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';

export function PlaceholderModulePage({ title, phase, description }) {
  return (
    <Card className="mx-auto max-w-xl p-6 text-center sm:p-8">
      <span className="inline-flex rounded-full bg-teal-50 px-3 py-1 text-xs font-semibold text-teal-800">
        {phase}
      </span>
      <h1 className="mt-3 text-xl font-bold text-slate-900">{title}</h1>
      <p className="mt-2 text-sm text-slate-600">{description}</p>
      <div className="mt-6">
        <Link to="/">
          <Button variant="secondary">Back to Overview</Button>
        </Link>
      </div>
    </Card>
  );
}
