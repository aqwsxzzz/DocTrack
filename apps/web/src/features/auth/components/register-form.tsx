import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { useNavigate } from "@tanstack/react-router";
import { toast } from "sonner";
import { isAxiosError } from "axios";
import { rateLimitMessage } from "@/lib/api-error";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form";
import { useRegisterMutation } from "../api/auth-queries";

const registerSchema = z.object({
  full_name: z.string().min(1, "Ingresá tu nombre completo"),
  email: z.string().email("Correo electrónico inválido"),
  password: z.string().min(8, "La contraseña debe tener al menos 8 caracteres"),
});

type RegisterValues = z.infer<typeof registerSchema>;

interface RegisterFormProps {
  token: string;
  /** When the invite is locked to an email, it is prefilled and read-only. */
  invitedEmail: string | null;
}

function registerErrorMessage(error: Error): string {
  const limited = rateLimitMessage(error);
  if (limited) {
    return limited;
  }
  if (!isAxiosError(error)) {
    return "No se pudo crear la cuenta. Intentá de nuevo";
  }
  if (error.response?.status === 409) {
    return "Ya existe una cuenta con este correo";
  }
  const detail: unknown = error.response?.data?.detail;
  if (error.response?.status === 400 && typeof detail === "string") {
    return detail;
  }
  return "No se pudo crear la cuenta. Intentá de nuevo";
}

export function RegisterForm({
  token,
  invitedEmail,
}: RegisterFormProps): React.JSX.Element {
  const navigate = useNavigate();
  const mutation = useRegisterMutation();
  const form = useForm<RegisterValues>({
    resolver: zodResolver(registerSchema),
    defaultValues: { full_name: "", email: invitedEmail ?? "", password: "" },
  });

  function onSubmit(values: RegisterValues): void {
    mutation.mutate(
      { ...values, invite_token: token },
      {
        onSuccess: () => navigate({ to: "/seguros" }),
        onError: (error) => toast.error(registerErrorMessage(error)),
      },
    );
  }

  return (
    <Form {...form}>
      <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4">
        <FormField
          control={form.control}
          name="full_name"
          render={({ field }) => (
            <FormItem>
              <FormLabel>Nombre completo</FormLabel>
              <FormControl>
                <Input autoComplete="name" {...field} />
              </FormControl>
              <FormMessage />
            </FormItem>
          )}
        />
        <FormField
          control={form.control}
          name="email"
          render={({ field }) => (
            <FormItem>
              <FormLabel>Correo electrónico</FormLabel>
              <FormControl>
                <Input
                  type="email"
                  autoComplete="email"
                  readOnly={invitedEmail !== null}
                  {...field}
                />
              </FormControl>
              <FormMessage />
            </FormItem>
          )}
        />
        <FormField
          control={form.control}
          name="password"
          render={({ field }) => (
            <FormItem>
              <FormLabel>Contraseña</FormLabel>
              <FormControl>
                <Input type="password" autoComplete="new-password" {...field} />
              </FormControl>
              <FormMessage />
            </FormItem>
          )}
        />
        <Button type="submit" className="w-full" disabled={mutation.isPending}>
          {mutation.isPending ? "Creando cuenta…" : "Crear cuenta"}
        </Button>
      </form>
    </Form>
  );
}
