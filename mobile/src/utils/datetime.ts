const TZ = 'Asia/Ho_Chi_Minh';

const dayShortFmt = new Intl.DateTimeFormat('vi-VN', {
  weekday: 'short',
  day: '2-digit',
  month: '2-digit',
  timeZone: TZ,
});

const timeFmt = new Intl.DateTimeFormat('vi-VN', {
  hour: '2-digit',
  minute: '2-digit',
  timeZone: TZ,
});

export function formatDayShort(iso: string) {
  try {
    return dayShortFmt.format(new Date(iso));
  } catch {
    return iso;
  }
}

export function formatTime(iso: string) {
  try {
    return timeFmt.format(new Date(iso));
  } catch {
    return iso;
  }
}
