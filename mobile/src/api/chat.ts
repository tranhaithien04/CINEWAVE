import { api } from './client';

export type ChatContext = {
  lastMovieSlug?: string;
  lastIntent?: string;
};

export type ChatHistoryItem = {
  role: 'user' | 'assistant';
  content: string;
};

export type ChatLink = {
  label: string;
  href: string;
  kind: 'movie' | 'booking' | 'list';
};

export type ChatShowtimeCard = {
  id: string;
  movieSlug: string;
  movieTitle: string;
  cinema: string;
  room: string;
  startsAt: string;
  priceBase: number;
  bookingHref: string;
  label: string;
};

export type ChatMovieCard = {
  slug: string;
  title: string;
  genres: string[];
  rating: string;
  href: string;
  actors?: string;
};

export type ChatReply = {
  reply: string;
  intent: string;
  links: ChatLink[];
  showtimes: ChatShowtimeCard[];
  movies: ChatMovieCard[];
  quickReplies: string[];
  context: ChatContext;
};

export function askChatbot(message: string, context?: ChatContext, history?: ChatHistoryItem[]) {
  return api<ChatReply>(
    '/chat',
    {
      method: 'POST',
      body: { message, context, history },
      // Agent có thể gọi nhiều tool Gemini → cần timeout dài hơn API thường
      timeoutMs: 60_000,
    },
  );
}
