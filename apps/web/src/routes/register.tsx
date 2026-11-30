import { createFileRoute, Link, redirect } from "@tanstack/react-router";
import { z } from "zod";
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { RegisterForm } from "@/features/auth/components/register-form";
import { useAuthStore } from "@/features/auth/store/auth-store";
import { useInvitePreviewQuery } from "@/features/invites/api/invites-queries";
import { rateLimitMessage } from "@/lib/api-error";

const searchSchema = z.object({
  token: z.string().optional().catch(undefined),
});

export const Route = createFileRoute("/register")({
  validateSearch: searchSchema,
  beforeLoad: () => {
    if (useAuthStore.getState().token) {
      throw redirect({ to: "/seguros" });
    }
  },
  component: RegisterPage,
});

function RegisterPage() {
  const { token } = Route.useSearch();
  return (
    <main className="flex min-h-screen items-center justify-center p-4">
      <Card className="w-full max-w-sm">
        <CardHeader>
          <CardTitle>Crear cuenta</CardTitle>
          <CardDescription>
            El acceso a DocTrack es solo por invitación.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <RegisterBody token={token ?? ""} />
        </CardContent>
        <CardFooter className="justify-center">
          <p className="text-sm text-muted-foreground">
            ¿Ya tenés cuenta?{" "}
            <Link to="/login" className="font-medium text-foreground underline">
              Ingresar
            </Link>
          </p>
        </CardFooter>
      </Card>
    </main>
  );
}

function RegisterBody({ token }: { token: string }): React.JSX.Element {
  const preview = useInvitePreviewQuery(token);

  if (!token) {
    return (
      <p className="text-sm text-muted-foreground">
        Necesitás un enlace de invitación. Pedíselo al administrador.
      </p>
    );
  }
  if (preview.isPending) {
    return <p className="text-sm text-muted-foreground">Verificando invitación…</p>;
  }
  if (preview.isError) {
    return (
      <p className="text-sm text-destructive">
        {rateLimitMessage(preview.error) ??
          "Esta invitación no es válida, ya se usó o venció. Pedí una nueva al administrador."}
      </p>
    );
  }
  return <RegisterForm token={token} invitedEmail={preview.data.email} />;
}
