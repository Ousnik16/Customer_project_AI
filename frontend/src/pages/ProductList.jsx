import { useEffect, useMemo, useState } from "react";
import ProductCard from "../components/ProductCard";
import { useProducts } from "../hooks/useProducts";

const PRODUCTS_PER_PAGE = 12;

function ProductList() {
  const { data, loading, error } = useProducts();
  const [currentPage, setCurrentPage] = useState(1);

  useEffect(() => {
    setCurrentPage(1);
  }, [data.length]);

  const totalPages = Math.max(1, Math.ceil(data.length / PRODUCTS_PER_PAGE));
  const paginatedProducts = useMemo(() => {
    const start = (currentPage - 1) * PRODUCTS_PER_PAGE;
    const end = start + PRODUCTS_PER_PAGE;
    return data.slice(start, end);
  }, [currentPage, data]);

  if (loading) {
    return <p>Loading products...</p>;
  }

  if (error) {
    return <p className="error">Error: {error}</p>;
  }

  return (
    <section>
      <h2>Products</h2>
      <div className="grid">
        {paginatedProducts.map((product) => (
          <ProductCard key={product.product_id} product={product} />
        ))}
      </div>
      <div className="pagination-row">
        <button
          type="button"
          className="page-btn"
          onClick={() => setCurrentPage((page) => Math.max(1, page - 1))}
          disabled={currentPage === 1}
        >
          Previous
        </button>
        <span className="muted">
          Page {currentPage} of {totalPages}
        </span>
        <button
          type="button"
          className="page-btn"
          onClick={() => setCurrentPage((page) => Math.min(totalPages, page + 1))}
          disabled={currentPage === totalPages}
        >
          Next
        </button>
      </div>
    </section>
  );
}

export default ProductList;
