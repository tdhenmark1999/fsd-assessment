"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { ArrowLeft, Package, Star, Tag } from "lucide-react";

import { getProduct } from "@/lib/api";
import { Product } from "@/lib/types";
import { formatDate, formatPrice } from "@/lib/utils";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";

export default function ProductDetailPage() {
  const params = useParams();
  const router = useRouter();
  const [product, setProduct] = useState<Product | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const id = Number(params.id);
    if (isNaN(id)) {
      setError("Invalid product ID");
      setLoading(false);
      return;
    }

    getProduct(id)
      .then(setProduct)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [params.id]);

  if (loading) {
    return (
      <div className="container mx-auto py-8 px-4 max-w-3xl">
        <Skeleton className="h-8 w-32 mb-8" />
        <Skeleton className="h-10 w-3/4 mb-4" />
        <Skeleton className="h-6 w-1/2 mb-8" />
        <div className="grid grid-cols-2 gap-4">
          {Array.from({ length: 6 }).map((_, i) => (
            <Skeleton key={i} className="h-20" />
          ))}
        </div>
      </div>
    );
  }

  if (error || !product) {
    return (
      <div className="container mx-auto py-8 px-4 max-w-3xl">
        <Button variant="ghost" onClick={() => router.back()} className="mb-8">
          <ArrowLeft className="h-4 w-4 mr-2" />
          Back
        </Button>
        <div className="text-center py-12">
          <p className="text-destructive text-lg">{error || "Product not found"}</p>
          <Button variant="outline" onClick={() => router.push("/")} className="mt-4">
            Go to Dashboard
          </Button>
        </div>
      </div>
    );
  }

  const stockStatus =
    product.stock_quantity === 0
      ? { label: "Out of Stock", color: "text-red-600" }
      : product.stock_quantity < 50
        ? { label: "Low Stock", color: "text-orange-600" }
        : { label: "In Stock", color: "text-green-600" };

  return (
    <div className="container mx-auto py-8 px-4 max-w-3xl">
      <Button variant="ghost" onClick={() => router.back()} className="mb-6">
        <ArrowLeft className="h-4 w-4 mr-2" />
        Back to Dashboard
      </Button>

      <div className="space-y-8">
        {/* Header */}
        <div>
          <div className="flex items-start justify-between gap-4">
            <div>
              <h1 className="text-3xl font-bold tracking-tight">{product.name}</h1>
              <p className="text-muted-foreground mt-1 font-mono text-sm">{product.sku}</p>
            </div>
            <span className="text-3xl font-bold">{formatPrice(product.price)}</span>
          </div>
          <div className="flex items-center gap-3 mt-4">
            <Badge variant="outline">{product.category}</Badge>
            <Badge variant="secondary">{product.brand}</Badge>
            <div className="flex items-center gap-1">
              <Star className="h-4 w-4 fill-yellow-400 text-yellow-400" />
              <span className="font-medium">{product.rating.toFixed(1)}</span>
            </div>
          </div>
        </div>

        {/* Description */}
        <div className="rounded-lg border p-6">
          <h2 className="text-lg font-semibold mb-2">Description</h2>
          <p className="text-muted-foreground leading-relaxed">{product.description}</p>
        </div>

        {/* Details Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          <div className="rounded-lg border p-4">
            <div className="flex items-center gap-2 text-muted-foreground mb-1">
              <Tag className="h-4 w-4" />
              <span className="text-sm">Category</span>
            </div>
            <p className="font-medium">{product.category}</p>
          </div>

          <div className="rounded-lg border p-4">
            <div className="flex items-center gap-2 text-muted-foreground mb-1">
              <Package className="h-4 w-4" />
              <span className="text-sm">Stock</span>
            </div>
            <p className={`font-medium ${stockStatus.color}`}>
              {product.stock_quantity.toLocaleString()} units ({stockStatus.label})
            </p>
          </div>

          <div className="rounded-lg border p-4">
            <div className="flex items-center gap-2 text-muted-foreground mb-1">
              <Star className="h-4 w-4" />
              <span className="text-sm">Rating</span>
            </div>
            <p className="font-medium">{product.rating.toFixed(1)} / 5.0</p>
          </div>
        </div>

        {/* Metadata */}
        <div className="text-sm text-muted-foreground border-t pt-4 flex gap-6">
          <span>Created: {formatDate(product.created_at)}</span>
          <span>Updated: {formatDate(product.updated_at)}</span>
        </div>
      </div>
    </div>
  );
}
