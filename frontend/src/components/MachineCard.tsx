import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { HealthRing } from './HealthRing';
import { StatusBadge } from './StatusBadge';
import { Button } from './ui/button';
import { Server, MapPin } from 'lucide-react';

export function MachineCard({ machine }: { machine: {
  id: string;
  name: string;
  status: string;
  healthScore: number;
  manufacturer?: string;
  model?: string;
  department?: string;
  location?: string;
  currentFault?: string | null;
  rul: number;
  failureProbability: number;
  temperature: number;
} }) {
  const navigate = useNavigate();
  const [hover, setHover] = useState(false);

  return (
    <motion.div
      whileHover={{ y: -3 }}
      onHoverStart={() => setHover(true)}
      onHoverEnd={() => setHover(false)}
      onClick={() => navigate(`/machines/${machine.id}`)}
      className="cursor-pointer rounded-xl border border-border bg-card p-4 shadow-sm transition-shadow hover:shadow-md"
    >
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center gap-2">
            <span className="text-xs font-mono text-muted-foreground">{machine.id}</span>
            <StatusBadge status={machine.status} size="sm" />
          </div>
          <h3 className="mt-2 text-sm font-semibold text-foreground">{machine.name}</h3>
          <p className="text-xs text-muted-foreground">
            {machine.manufacturer} · {machine.model}
          </p>
        </div>
        <HealthRing score={machine.healthScore} size={64} strokeWidth={5} />
      </div>

      <div className="mt-3 flex flex-col gap-1 text-xs text-muted-foreground">
        <div className="flex items-center gap-1.5">
          <Server size={12} />
          <span>{machine.department}</span>
        </div>
        <div className="flex items-center gap-1.5">
          <MapPin size={12} />
          <span>{machine.location}</span>
        </div>
      </div>

      {machine.currentFault && (
        <div className="mt-3 rounded-lg border border-critical/30 bg-critical/10 px-3 py-2 text-xs text-critical">
          {machine.currentFault}
        </div>
      )}

      <div className="mt-4 grid grid-cols-3 gap-2 border-t border-border pt-3">
        <div>
          <div className="text-[10px] text-muted-foreground">RUL</div>
          <div className="text-sm font-semibold text-foreground">{machine.rul}d</div>
        </div>
        <div>
          <div className="text-[10px] text-muted-foreground">Failure Risk</div>
          <div
            className="text-sm font-semibold"
            style={{
              color:
                machine.failureProbability > 60
                  ? 'var(--status-critical-text)'
                  : machine.failureProbability > 30
                  ? 'var(--status-warning-text)'
                  : 'var(--status-healthy-text)',
            }}
          >
            {machine.failureProbability}%
          </div>
        </div>
        <div>
          <div className="text-[10px] text-muted-foreground">Temp</div>
          <div className="text-sm font-semibold text-foreground">{machine.temperature}°C</div>
        </div>
      </div>

      <div className={`${hover ? 'opacity-100' : 'opacity-0'} mt-3 transition-opacity`}>
        <Button variant="outline" size="sm" className="w-full" onClick={(e) => { e.stopPropagation(); navigate(`/machines/${machine.id}`); }}>
          View Details
        </Button>
      </div>
    </motion.div>
  );
}
