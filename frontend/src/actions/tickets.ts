'use server'

import { SupportFormState, Ticket } from "@/utils/types"

const createTicket = async (data: SupportFormState) => {
    const res = await fetch('http://127.0.0.1:8000/tickets/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            ...data,
            author_id: crypto.randomUUID(),
            operator_id: crypto.randomUUID()
        }),
    });
    if (!res.ok) {
        const err = await res.json().catch(() => null);
        return { ok: false as const, error: err?.detail ?? `HTTP ${res.status}` };
    }
    const resp_data: Ticket = await res.json();
    return { ok: true, ticket: resp_data.id };
}

export default createTicket