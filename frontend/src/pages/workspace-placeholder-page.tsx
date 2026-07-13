/** Temporary page used to verify the shared application canvas before page implementation begins. */
export function WorkspacePlaceholderPage() {
  return (
    <section className="flex min-h-[calc(100vh-4rem)] items-center justify-center">
      <div className="max-w-md text-center">
        <p className="text-sm font-semibold uppercase tracking-[0.16em] text-blue-600 dark:text-blue-400">FinOps Intelligence</p>
        <h1 className="mt-3 text-3xl font-bold tracking-tight sm:text-4xl">Workspace foundation ready</h1>
        <p className="mt-4 text-sm leading-6 text-slate-600 dark:text-slate-400">
          Navigation and dashboard modules will be introduced as separate, reviewable increments.
        </p>
      </div>
    </section>
  );
}
