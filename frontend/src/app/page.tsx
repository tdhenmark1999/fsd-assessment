"use client";

import { DataTable } from "@/components/data-table";

export default function HomePage() {
  return (
    <div className="container mx-auto py-8 px-4">
      <div className="mb-8">
        <h1 className="text-3xl font-bold tracking-tight">Product Dashboard</h1>
        <p className="text-muted-foreground mt-1">
          Browse and search through the product catalog
        </p>
      </div>
      <DataTable />
    </div>
  );
}
