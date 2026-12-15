
import { useEffect, useMemo, useState } from "react";

import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  PieChart,
  Pie,
  Cell
} from "recharts";

import {
  getClaimMetrics,
  getRiskSummary,
  getInvestigationCases,
  getClaimRisk,
  getNotifications,
  getSlaReviews
} from "./api";

import "./App.css";

const COLORS = [
  "#2563eb",
  "#16a34a",
  "#f59e0b",
  "#dc2626",
  "#9333ea"
];

const RISK_COLORS = {
  High: "#dc2626",
  Medium: "#f59e0b",
  Low: "#16a34a"
};

function formatCurrency(amount) {
  return Number(amount || 0).toLocaleString("en-IN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  });
}

function formatDate(value) {
  if (!value) return "N/A";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return value;
  }

  return date.toLocaleString("en-IN");
}

function getErrorMessage(err, fallback) {
  return (
    err.response?.data?.detail ||
    err.message ||
    fallback
  );
}

function App() {
  // Dashboard data
  const [metrics, setMetrics] = useState([]);
  const [riskSummary, setRiskSummary] = useState([]);
  const [investigationCases, setInvestigationCases] = useState([]);
  const [notifications, setNotifications] = useState([]);
  const [slaReviews, setSlaReviews] = useState([]);

  // Loading and error states
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [riskError, setRiskError] = useState("");
  const [casesError, setCasesError] = useState("");
  const [notificationsError, setNotificationsError] = useState("");
  const [slaError, setSlaError] = useState("");

  // Dashboard filters
  const [selectedType, setSelectedType] = useState("All");
  const [selectedStatus, setSelectedStatus] = useState("All");

  // Individual Claim Risk Details
  const [claimId, setClaimId] = useState("");
  const [claimRisk, setClaimRisk] = useState(null);
  const [claimRiskError, setClaimRiskError] = useState("");
  const [claimRiskLoading, setClaimRiskLoading] = useState(false);

  // Fetch dashboard information
  useEffect(() => {
    let isMounted = true;
    let isFetching = false;

    const fetchDashboardData = async () => {
      if (isFetching) return;

      isFetching = true;

      // Claim metrics
      try {
        const data = await getClaimMetrics();

        if (isMounted) {
          setMetrics(data.claim_metrics || []);
          setError("");
          setLoading(false);
        }
      } catch (err) {
        if (isMounted) {
          setError(
            getErrorMessage(
              err,
              "Unable to fetch claim metrics"
            )
          );
          setLoading(false);
        }
      }

      // Risk summary
      try {
        const data = await getRiskSummary();

        if (isMounted) {
          setRiskSummary(data.risk_summary || []);
          setRiskError("");
        }
      } catch (err) {
        if (isMounted) {
          setRiskError(
            getErrorMessage(
              err,
              "Unable to fetch risk analytics"
            )
          );
        }
      }

      // Investigation cases
      try {
        const data = await getInvestigationCases();

        if (isMounted) {
          setInvestigationCases(
            data.investigation_cases || []
          );
          setCasesError("");
        }
      } catch (err) {
        if (isMounted) {
          setCasesError(
            getErrorMessage(
              err,
              "Unable to fetch investigation cases"
            )
          );
        }
      }

      // Notifications
      try {
        const data = await getNotifications();

        if (isMounted) {
          setNotifications(data.notifications || []);
          setNotificationsError("");
        }
      } catch (err) {
        if (isMounted) {
          setNotificationsError(
            getErrorMessage(
              err,
              "Unable to fetch notifications"
            )
          );
        }
      }

      // SLA reviews
      try {
        const data = await getSlaReviews();

        if (isMounted) {
          setSlaReviews(data.sla_reviews || []);
          setSlaError("");
        }
      } catch (err) {
        if (isMounted) {
          setSlaError(
            getErrorMessage(
              err,
              "Unable to fetch SLA reviews"
            )
          );
        }
      }

      if (isMounted) {
        setLoading(false);
      }

      isFetching = false;
    };

    fetchDashboardData();

    const intervalId = setInterval(
      fetchDashboardData,
      30000
    );

    return () => {
      isMounted = false;
      clearInterval(intervalId);
    };
  }, []);

  // Dropdown values
  const claimTypes = [
    "All",
    ...new Set(metrics.map((item) => item.claim_type))
  ];

  const claimStatuses = [
    "All",
    ...new Set(metrics.map((item) => item.status))
  ];

  // Apply filters
  const filteredMetrics = useMemo(() => {
    return metrics.filter((item) => {
      const matchesType =
        selectedType === "All" ||
        item.claim_type === selectedType;

      const matchesStatus =
        selectedStatus === "All" ||
        item.status === selectedStatus;

      return matchesType && matchesStatus;
    });
  }, [metrics, selectedType, selectedStatus]);

  // Dashboard KPIs
  const totalClaims = filteredMetrics.reduce(
    (sum, item) =>
      sum + Number(item.total_claims || 0),
    0
  );

  const totalAmount = filteredMetrics.reduce(
    (sum, item) =>
      sum + Number(item.total_claimed_amount || 0),
    0
  );

  const averageAmount = totalClaims
    ? totalAmount / totalClaims
    : 0;

  const claimCategoryCount = new Set(
    filteredMetrics.map((item) => item.claim_type)
  ).size;

  // Claims by type
  const claimTypeMap = {};

  filteredMetrics.forEach((item) => {
    const type = item.claim_type;

    claimTypeMap[type] =
      (claimTypeMap[type] || 0) +
      Number(item.total_claims || 0);
  });

  const claimTypeData = Object.entries(
    claimTypeMap
  ).map(([name, claims]) => ({
    name,
    claims
  }));

  // Claims by status
  const statusMap = {};

  filteredMetrics.forEach((item) => {
    const status = item.status;

    statusMap[status] =
      (statusMap[status] || 0) +
      Number(item.total_claims || 0);
  });

  const statusData = Object.entries(
    statusMap
  ).map(([name, value]) => ({
    name,
    value
  }));

  // Risk analytics
  const riskTotalClaims = riskSummary.reduce(
    (sum, item) =>
      sum + Number(item.total_claims || 0),
    0
  );

  const highRiskClaims = riskSummary.find(
    (item) => item.risk_category === "High"
  );

  const highRiskAmount = highRiskClaims
    ? Number(highRiskClaims.total_claimed_amount || 0)
    : 0;

  const riskChartData = riskSummary.map((item) => ({
    name: item.risk_category,
    claims: Number(item.total_claims || 0)
  }));

  // Notification KPIs
  const totalNotifications = notifications.length;

  const sentNotifications = notifications.filter(
    (item) =>
      String(item.status || "").toUpperCase() === "SENT"
  ).length;

  const pendingNotifications = notifications.filter(
    (item) =>
      String(item.status || "").toUpperCase() === "PENDING"
  ).length;

  // SLA KPIs
  const totalSlaReviews = slaReviews.length;

  const slaCandidates = slaReviews.filter(
    (item) =>
      item.sla_status === "SLA_REVIEW_CANDIDATE"
  ).length;

  const withinSlaWindow = slaReviews.filter(
    (item) =>
      item.sla_status === "WITHIN_SLA_WINDOW"
  ).length;

  // Individual claim risk search
  const searchClaimRisk = async () => {
    if (!claimId.trim()) {
      setClaimRiskError("Please enter a Claim ID.");
      setClaimRisk(null);
      return;
    }

    setClaimRiskLoading(true);
    setClaimRiskError("");
    setClaimRisk(null);

    try {
      const data = await getClaimRisk(claimId.trim());

      if (data.claim_risk) {
        setClaimRisk(data.claim_risk);
      } else {
        setClaimRisk(data);
      }
    } catch (err) {
      setClaimRiskError(
        getErrorMessage(
          err,
          "Unable to fetch claim risk details"
        )
      );
    } finally {
      setClaimRiskLoading(false);
    }
  };

  const clearFilters = () => {
    setSelectedType("All");
    setSelectedStatus("All");
  };

  if (loading) {
    return (
      <div className="loading">
        Loading InsureIQ360 Dashboard...
      </div>
    );
  }

  if (error && metrics.length === 0) {
    return (
      <div className="error">
        Connection Error: {error}
      </div>
    );
  }

  return (
    <div className="dashboard">

      {/* Header */}
      <header className="dashboard-header">
        <div>
          <h1>InsureIQ360</h1>
          <p>
            Insurance Claims & Risk Analytics Platform
          </p>
        </div>

        <span className="api-status">
          ● API Connected
        </span>
      </header>

      {/* Dashboard Overview */}
      <section>
        <h2>Dashboard Overview</h2>

        <p>
          Live analytics retrieved from Databricks Gold
        </p>

        <div className="filter-container">

          <div className="filter-group">
            <label htmlFor="claimType">
              Claim Type
            </label>

            <select
              id="claimType"
              value={selectedType}
              onChange={(e) =>
                setSelectedType(e.target.value)
              }
            >
              {claimTypes.map((type) => (
                <option key={type} value={type}>
                  {type}
                </option>
              ))}
            </select>
          </div>

          <div className="filter-group">
            <label htmlFor="claimStatus">
              Claim Status
            </label>

            <select
              id="claimStatus"
              value={selectedStatus}
              onChange={(e) =>
                setSelectedStatus(e.target.value)
              }
            >
              {claimStatuses.map((status) => (
                <option key={status} value={status}>
                  {status}
                </option>
              ))}
            </select>
          </div>

          <button
            className="clear-button"
            onClick={clearFilters}
          >
            Clear Filters
          </button>

        </div>

        <div className="kpi-container">

          <div className="kpi-card">
            <h3>Total Claims</h3>
            <h2>{totalClaims}</h2>
          </div>

          <div className="kpi-card">
            <h3>Total Claimed Amount</h3>
            <h2>₹{formatCurrency(totalAmount)}</h2>
          </div>

          <div className="kpi-card">
            <h3>Average Claim Amount</h3>
            <h2>₹{formatCurrency(averageAmount)}</h2>
          </div>

          <div className="kpi-card">
            <h3>Claim Categories</h3>
            <h2>{claimCategoryCount}</h2>
          </div>

        </div>
      </section>

      {/* Claims Analytics */}
      <section>
        <h2>Claims Analytics</h2>

        <div className="charts-container">

          <div className="chart-card">
            <h3>Claims by Type</h3>

            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={claimTypeData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Legend />

                <Bar
                  dataKey="claims"
                  fill="#2563eb"
                  name="Total Claims"
                />
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="chart-card">
            <h3>Claims by Status</h3>

            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={statusData}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  outerRadius={100}
                  label
                >
                  {statusData.map((entry, index) => (
                    <Cell
                      key={entry.name}
                      fill={COLORS[index % COLORS.length]}
                    />
                  ))}
                </Pie>

                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>

        </div>
      </section>

      {/* Insurance Risk Analytics */}
      <section>
        <h2>Insurance Risk Analytics</h2>

        <p>
          Claim amount classification retrieved from Databricks Gold
        </p>

        {riskError ? (
          <p className="error">
            Risk analytics unavailable: {riskError}
          </p>
        ) : (
          <>
            <div className="kpi-container">

              <div className="kpi-card">
                <h3>Risk Analyzed Claims</h3>
                <h2>{riskTotalClaims}</h2>
              </div>

              <div className="kpi-card">
                <h3>High Amount Claims</h3>
                <h2>{highRiskClaims?.total_claims || 0}</h2>
              </div>

              <div className="kpi-card">
                <h3>High Amount Claim Value</h3>
                <h2>₹{formatCurrency(highRiskAmount)}</h2>
              </div>

            </div>

            <div className="charts-container">

              <div className="chart-card">
                <h3>Claim Amount Risk Distribution</h3>

                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie
                      data={riskChartData}
                      dataKey="claims"
                      nameKey="name"
                      cx="50%"
                      cy="50%"
                      outerRadius={100}
                      label
                    >
                      {riskChartData.map((entry) => (
                        <Cell
                          key={entry.name}
                          fill={
                            RISK_COLORS[entry.name] ||
                            "#9333ea"
                          }
                        />
                      ))}
                    </Pie>

                    <Tooltip />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </div>

              <div className="chart-card">
                <h3>Risk Category Details</h3>

                <div className="table-container">
                  <table>
                    <thead>
                      <tr>
                        <th>Category</th>
                        <th>Total Claims</th>
                        <th>Total Amount</th>
                        <th>Average Amount</th>
                      </tr>
                    </thead>

                    <tbody>
                      {riskSummary.map((item) => (
                        <tr key={item.risk_category}>
                          <td>
                            <strong>{item.risk_category}</strong>
                          </td>
                          <td>{item.total_claims}</td>
                          <td>
                            ₹{formatCurrency(
                              item.total_claimed_amount
                            )}
                          </td>
                          <td>
                            ₹{formatCurrency(
                              item.average_claim_amount
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

            </div>
          </>
        )}
      </section>

      {/* Claim Details */}
      <section>
        <h2>Claim Details</h2>

        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Claim Type</th>
                <th>Status</th>
                <th>Total Claims</th>
                <th>Total Claimed Amount</th>
                <th>Average Claim Amount</th>
              </tr>
            </thead>

            <tbody>
              {filteredMetrics.length > 0 ? (
                filteredMetrics.map((item, index) => (
                  <tr
                    key={`${item.claim_type}-${item.status}-${index}`}
                  >
                    <td>{item.claim_type}</td>
                    <td>{item.status}</td>
                    <td>{item.total_claims}</td>
                    <td>
                      ₹{formatCurrency(
                        item.total_claimed_amount
                      )}
                    </td>
                    <td>
                      ₹{formatCurrency(
                        item.average_claim_amount
                      )}
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="5" className="no-data">
                    No claims found for the selected filters.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        {error && (
          <p className="error">
            Latest claim metrics refresh failed: {error}.
            Showing previously loaded data.
          </p>
        )}
      </section>

      {/* Individual Claim Risk Details */}
      <section>
        <h2>Individual Claim Risk Details</h2>

        <p>
          Search for a claim to view its risk intelligence.
        </p>

        <div className="filter-container">
          <div className="filter-group">
            <label htmlFor="claimId">
              Enter Claim ID
            </label>

            <input
              id="claimId"
              type="number"
              value={claimId}
              onChange={(e) => setClaimId(e.target.value)}
              placeholder="Enter Claim ID"
            />
          </div>

          <button
            className="clear-button"
            onClick={searchClaimRisk}
            disabled={claimRiskLoading}
          >
            {claimRiskLoading ? "Searching..." : "Search Claim"}
          </button>
        </div>

        {claimRiskError && (
          <p className="error">{claimRiskError}</p>
        )}

        {claimRisk && (
          <div className="chart-card">
            <h3>Claim Risk Information</h3>

            <div className="table-container">
              <table>
                <tbody>
                  <tr>
                    <th>Claim ID</th>
                    <td>{claimRisk.claim_id}</td>
                  </tr>

                  <tr>
                    <th>Claimed Amount</th>
                    <td>
                      ₹{formatCurrency(
                        claimRisk.claimed_amount
                      )}
                    </td>
                  </tr>

                  <tr>
                    <th>Claim Type</th>
                    <td>{claimRisk.claim_type || "N/A"}</td>
                  </tr>

                  <tr>
                    <th>Severity</th>
                    <td>{claimRisk.severity || "N/A"}</td>
                  </tr>

                  <tr>
                    <th>Anomaly</th>
                    <td>
                      {claimRisk.anomaly_flag == null
                        ? "N/A"
                        : claimRisk.anomaly_flag
                          ? "Yes"
                          : "No"}
                    </td>
                  </tr>

                  <tr>
                    <th>Anomaly Score</th>
                    <td>
                      {claimRisk.anomaly_score ?? "N/A"}
                    </td>
                  </tr>

                  <tr>
                    <th>Investigation Priority</th>
                    <td>
                      {claimRisk.investigation_priority || "N/A"}
                    </td>
                  </tr>

                  <tr>
                    <th>Repair Review Flag</th>
                    <td>
                      {claimRisk.repair_review_flag == null
                        ? "N/A"
                        : claimRisk.repair_review_flag
                          ? "Yes"
                          : "No"}
                    </td>
                  </tr>

                  <tr>
                    <th>Total Repair Exposure Gap</th>
                    <td>
                      ₹{formatCurrency(
                        claimRisk.total_repair_exposure_gap
                      )}
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        )}
      </section>

      {/* Investigation Cases */}
      <section>
        <h2>Investigation Cases</h2>

        <p>
          Automated investigation cases generated by the risk engine.
        </p>

        {casesError && (
          <p className="error">{casesError}</p>
        )}

        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Case ID</th>
                <th>Claim ID</th>
                <th>Claim Amount</th>
                <th>Priority</th>
                <th>Status</th>
                <th>Trigger Reason</th>
                <th>Created At</th>
              </tr>
            </thead>

            <tbody>
              {investigationCases.length > 0 ? (
                investigationCases.map((item) => (
                  <tr key={item.case_id}>
                    <td>{item.case_id}</td>
                    <td>{item.claim_id}</td>
                    <td>
                      ₹{formatCurrency(item.claimed_amount)}
                    </td>
                    <td>{item.case_priority}</td>
                    <td>{item.case_status}</td>
                    <td>{item.trigger_reason}</td>
                    <td>{formatDate(item.created_at)}</td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="7">
                    No investigation cases found.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>

      {/* Notifications */}
      <section>
        <h2>Notifications</h2>

        <p>
          Email and Slack notification records retrieved from Databricks Gold.
        </p>

        {notificationsError && (
          <p className="error">{notificationsError}</p>
        )}

        <div className="kpi-container">

          <div className="kpi-card">
            <h3>Total Notifications</h3>
            <h2>{totalNotifications}</h2>
          </div>

          <div className="kpi-card">
            <h3>Sent Notifications</h3>
            <h2>{sentNotifications}</h2>
          </div>

          <div className="kpi-card">
            <h3>Pending Notifications</h3>
            <h2>{pendingNotifications}</h2>
          </div>

        </div>

        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Notification ID</th>
                <th>Claim ID</th>
                <th>Priority</th>
                <th>Channel</th>
                <th>Recipient</th>
                <th>Status</th>
                <th>Trigger Reason</th>
                <th>Created At</th>
              </tr>
            </thead>

            <tbody>
              {notifications.length > 0 ? (
                notifications.map((item) => (
                  <tr key={item.notification_id}>
                    <td>{item.notification_id}</td>
                    <td>{item.claim_id}</td>
                    <td>{item.priority}</td>
                    <td>{item.channel}</td>
                    <td>{item.recipient}</td>
                    <td>{item.status}</td>
                    <td>{item.trigger_reason}</td>
                    <td>{formatDate(item.created_at)}</td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="8">
                    No notifications found.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>

      {/* SLA Reviews */}
      <section>
        <h2>SLA Reviews</h2>

        <p>
          Support ticket records identified for SLA review.
          These are review candidates, not confirmed SLA breaches.
        </p>

        {slaError && (
          <p className="error">{slaError}</p>
        )}

        <div className="kpi-container">

          <div className="kpi-card">
            <h3>Total SLA Reviews</h3>
            <h2>{totalSlaReviews}</h2>
          </div>

          <div className="kpi-card">
            <h3>Review Candidates</h3>
            <h2>{slaCandidates}</h2>
          </div>

          <div className="kpi-card">
            <h3>Within SLA Window</h3>
            <h2>{withinSlaWindow}</h2>
          </div>

        </div>

        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Ticket ID</th>
                <th>Customer ID</th>
                <th>Claim ID</th>
                <th>Issue Type</th>
                <th>Created At</th>
                <th>Ticket Age (Hours)</th>
                <th>SLA Status</th>
              </tr>
            </thead>

            <tbody>
              {slaReviews.length > 0 ? (
                slaReviews.slice(0, 50).map((item) => (
                  <tr key={item.ticket_id}>
                    <td>{item.ticket_id}</td>
                    <td>{item.customer_id}</td>
                    <td>{item.claim_id}</td>
                    <td>{item.issue_type}</td>
                    <td>{formatDate(item.created_at)}</td>
                    <td>{item.ticket_age_hours}</td>
                    <td>{item.sla_status}</td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="7">
                    No SLA review records found.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        {slaReviews.length > 50 && (
          <p>
            Showing the first 50 of {totalSlaReviews} SLA review records.
          </p>
        )}
      </section>

      {/* Footer */}
      <footer>
        InsureIQ360 | Databricks + Kafka + FastAPI + React

        <p>
          Dashboard refresh interval: 30 seconds
        </p>
      </footer>

    </div>
  );
}

export default App;
