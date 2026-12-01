import JobsTable from "./JobsTable";
import OrdersSideTable from "./OrdersSideTable";

// Live job queue and order status, side by side on wide screens. Each table
// fills its cell and scrolls internally, so the cells set the height. On wide
// screens the cells fill the viewport below the nav bar.
export default function JobsPage() {
  return (
    <div className="grid gap-4 lg:grid-cols-2">
      <div className="h-[440px] min-w-0 lg:h-[calc(100vh-9rem)] lg:min-h-[600px]">
        <JobsTable />
      </div>
      <div className="h-[360px] min-w-0 lg:h-[calc(100vh-9rem)] lg:min-h-[600px]">
        <OrdersSideTable />
      </div>
    </div>
  );
}
