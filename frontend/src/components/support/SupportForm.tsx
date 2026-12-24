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
    <div className="max-w-125 mx-auto p-5">
      <h2>Create Support Ticket</h2>
      <form onSubmit={handleSubmit(handleSubmitForm)} className="flex flex-col gap-4">
        <div>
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
            className="w-full p-2.5"
          />
          {errors.title && <p className="text-red-500 text-xs mt-1">{errors.title.message}</p>}
        </div>
        <div>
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
            className="w-full p-2.5 min-h-25 resize-y"
          />
          {errors.description && <p className="text-red-500 text-xs mt-1">{errors.description.message}</p>}
        </div>
        <button type="submit" className="py-2.5 px-5 cursor-pointer">Submit</button>

        {serverError && <p className="text-red-500">{serverError}</p>}
        {success && <p className="text-green-500">Ticket created</p>}
      </form>
      {ticketId && <SupportLogs id={ticketId} />}
    </div>
  );
};

export default SupportForm;
