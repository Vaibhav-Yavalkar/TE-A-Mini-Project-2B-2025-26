import api from "./api";

export const submitIssue = (formData) => {
  const payload = new FormData();
  payload.append("description",    formData.description);
  payload.append("urgency",        formData.urgency);
  payload.append("location_label", formData.locationLabel);
  payload.append("source",         "user_reported");
  if (formData.lat  != null) payload.append("lat",   formData.lat);
  if (formData.lng  != null) payload.append("lng",   formData.lng);
  if (formData.image)        payload.append("image", formData.image);
  return api.post("/issues", payload, {
    headers: { "Content-Type": "multipart/form-data" },
  });
};

export const getIssues = (params = {}) =>
  api.get("/issues", { params });

/** Fetch only the current user's issues — powers MyPostsPage. */
export const getMyIssues = (params = {}) =>
  api.get("/issues/mine", { params });

export const updateIssueStatus = (issueId, status) =>
  api.patch(`/issues/${issueId}/status`, { status });

export const upvoteIssue = (issueId) =>
  api.post(`/issues/${issueId}/upvote`);

/** Delete an issue. Only the owner or an admin can do this. */
export const deleteIssue = (issueId) =>
  api.delete(`/issues/${issueId}`);