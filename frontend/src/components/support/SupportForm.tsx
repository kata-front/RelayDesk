"use client";

import { SupportFormState } from "@/utils/types";
import { FC, useState } from "react";
import { useForm } from "react-hook-form";

import createTicket from "@/actions/tickets";
import SupportLogs from "./SupportLogs";
import { UUID } from "crypto";

const SupportForm: FC = () => {
  const [serverError, setServerError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);
  const [ticketId, setTicketId] = useState<UUID | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors },
    reset,
  } = useForm<SupportFormState>();

  const handleSubmitForm = async (data: SupportFormState) => {
    setServerError(null);
    setSuccess(false);

    const result = await createTicket(data);

    if (!result.ok) {
      setServerError(
        typeof result.error === "string"
          ? result.error
          : JSON.stringify(result.error),
      );
      return;
    }
    setSuccess(true);
    setTicketId(result.ticket);
    reset();
  };

  return (
    <>
      <form onSubmit={handleSubmit(handleSubmitForm)}>
        <input
          type="text"
          placeholder="Title"
          {...register("title", {
            required: "Title is required",
            minLength: {
              value: 3,
              message: "Title must be at least 3 characters",
            },
            maxLength: {
              value: 100,
              message: "Title must be less than 100 characters",
            },
          })}
        />
        {errors.title && <p>{errors.title.message}</p>}
        <textarea
          placeholder="Description"
          {...register("description", {
            required: "Description is required",
            minLength: {
              value: 3,
              message: "Description must be at least 3 characters",
            },
            maxLength: {
              value: 1000,
              message: "Description must be less than 1000 characters",
            },
          })}
        />
        {errors.description && <p>{errors.description.message}</p>}
        <button type="submit">Submit</button>

        {serverError && <p style={{ color: "red" }}>{serverError}</p>}
        {success && <p style={{ color: "green" }}>Ticket created</p>}
      </form>
      {ticketId && <SupportLogs id={ticketId} />}
    </>
  );
};

export default SupportForm;
