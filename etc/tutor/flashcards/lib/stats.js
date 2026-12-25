import { CARD_LEARNING, CARD_NEW, CARD_RELEARNING, CARD_REVIEW } from "./model.js";
import { addDays, endOfLocalDay, localDateKey, startOfLocalDay } from "./time.js";

export function reviewedToday(state, now = new Date()) {
  const key = localDateKey(now);
  return state.daily[key]?.reviewed || 0;
}

export function dueTodayCount(state, now = new Date()) {
  const end = endOfLocalDay(now);
  return state.cards.filter((card) => {
    if (card.suspended) return false;
    if (card.buriedUntil && new Date(card.buriedUntil) > now) return false;
    if (card.state === CARD_NEW) return true;
    return new Date(card.due) <= end;
  }).length;
}

export function streakDays(state, now = new Date()) {
  let streak = 0;
  let cursor = startOfLocalDay(now);
  if (!(state.daily[localDateKey(cursor)]?.reviewed > 0)) {
    cursor = addDays(cursor, -1);
  }
  while (state.daily[localDateKey(cursor)]?.reviewed > 0) {
    streak += 1;
    cursor = addDays(cursor, -1);
  }
  return streak;
}

export function forecast(state, days = 14, now = new Date()) {
  const start = startOfLocalDay(now);
  const buckets = [];
  for (let i = 0; i < days; i += 1) {
    const day = addDays(start, i);
    const key = localDateKey(day);
    const end = endOfLocalDay(day);
    const count = state.cards.filter((card) => {
      if (card.suspended || card.state === CARD_NEW) return false;
      const due = new Date(card.due);
      if (i === 0) return due <= end;
      return localDateKey(due) === key;
    }).length;
    buckets.push({ key, count });
  }
  return buckets;
}

export function stateBreakdown(state) {
  const counts = { New: 0, Learning: 0, Young: 0, Mature: 0, Suspended: 0 };
  state.cards.forEach((card) => {
    if (card.suspended) {
      counts.Suspended += 1;
      return;
    }
    if (card.state === CARD_NEW) counts.New += 1;
    else if (card.state === CARD_LEARNING || card.state === CARD_RELEARNING) counts.Learning += 1;
    else if (card.state === CARD_REVIEW && (card.scheduled_days || 0) >= 21) counts.Mature += 1;
    else counts.Young += 1;
  });
  return counts;
}

export function retentionEstimate(state) {
  const logs = state.reviewLog.filter((log) => log.state === CARD_REVIEW);
  if (!logs.length) return null;
  const passed = logs.filter((log) => log.rating !== 1).length;
  return passed / logs.length;
}
