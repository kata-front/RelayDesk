import { UUID } from "crypto";

export type SupportFormState = {
    title: string;
    description: string;
}

export type Ticket = {
    id: UUID;
    author_id: UUID;
    operator_id: UUID;
    title: string;
    description: string;
    status: string;
    priority: number;
    created_at: string;
    updated_at: string;
}