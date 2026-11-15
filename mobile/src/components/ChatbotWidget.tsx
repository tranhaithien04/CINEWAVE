import React, { useEffect, useMemo, useRef, useState } from 'react';
import {
  ActivityIndicator,
  FlatList,
  KeyboardAvoidingView,
  Modal,
  Platform,
  Pressable,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  useWindowDimensions,
  View,
} from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import type { NavigationContainerRef } from '@react-navigation/native';
import { Bot, MessageCircle, Send, Ticket, X } from 'lucide-react-native';

import {
  askChatbot,
  type ChatContext,
  type ChatHistoryItem,
  type ChatReply,
} from '../api/chat';
import { ApiError } from '../api/client';
import { colors, radius, spacing } from '../constants/theme';
import { formatVnd } from '../data/mock-data';
import { formatDayShort, formatTime } from '../utils/datetime';

type ChatMessage = {
  id: string;
  role: 'user' | 'assistant';
  text: string;
  payload?: ChatReply;
};

const WELCOME: ChatMessage = {
  id: 'welcome',
  role: 'assistant',
  text: 'Xin chào! Mình là CineWave Agent. Hỏi suất chiếu linh hoạt, diễn viên, thời lượng, phim đang/sắp chiếu, hoặc chủ đề phim — mình tra catalog thật và dẫn bạn đặt vé.',
  payload: {
    reply: '',
    intent: 'greeting',
    links: [],
    showtimes: [],
    movies: [],
    quickReplies: ['8h có suất nào?', 'Phim đang chiếu', 'Diễn viên của phim?', 'Phim tình cảm'],
    context: {},
  },
};

const HIDDEN_ROUTES = new Set([
  'Login',
  'Register',
  'VerifyEmail',
  'StaffScan',
  'Gate',
  'AdminSuite',
]);

const TAB_ROUTES = new Set([
  'HomeTab',
  'MoviesTab',
  'TicketsTab',
  'NotificationsTab',
  'ProfileTab',
  'MainTabs',
]);

function collectRouteNames(state: { routes?: Array<{ name?: string; state?: unknown }>; index?: number } | undefined) {
  const names: string[] = [];
  let current: typeof state = state;
  while (current?.routes?.length) {
    const route = current.routes[current.index ?? 0];
    if (!route?.name) break;
    names.push(route.name);
    current = route.state as typeof state;
  }
  return names;
}

function routeShouldHide(routeNames: string[]) {
  return routeNames.some((name) => HIDDEN_ROUTES.has(name));
}

function parseBookingHref(href: string): { showtimeId?: string; movieSlug?: string; list?: boolean } {
  const booking = href.match(/\/showtimes\/([^/]+)\/seats/);
  if (booking?.[1]) return { showtimeId: decodeURIComponent(booking[1]) };
  const movie = href.match(/\/movies\/([^/?#]+)/);
  if (movie?.[1]) return { movieSlug: decodeURIComponent(movie[1]) };
  if (href.includes('/movies')) return { list: true };
  return {};
}

export function ChatbotWidget({
  navigationRef,
}: {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  navigationRef: NavigationContainerRef<any>;
}) {
  const insets = useSafeAreaInsets();
  const { width, height } = useWindowDimensions();
  const [routeNames, setRouteNames] = useState<string[]>([]);
  const [open, setOpen] = useState(false);
  const [input, setInput] = useState('');
  const [pending, setPending] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([WELCOME]);
  const [context, setContext] = useState<ChatContext>({});
  const listRef = useRef<FlatList<ChatMessage>>(null);

  useEffect(() => {
    const sync = () => {
      if (!navigationRef.isReady()) return;
      setRouteNames(collectRouteNames(navigationRef.getRootState()));
    };
    sync();
    const unsub = navigationRef.addListener('state', sync);
    return unsub;
  }, [navigationRef]);

  const panelWidth = Math.min(width - 24, 420);
  const panelHeight = Math.min(height * 0.72, 560);

  const hidden = routeShouldHide(routeNames);
  const onTabs = routeNames.some((name) => TAB_ROUTES.has(name)) && !routeNames.some((name) =>
    ['MovieDetail', 'SeatMap', 'Checkout', 'TicketDetail', 'ChangeShowtime'].includes(name),
  );

  useEffect(() => {
    if (!open) return;
    const timer = setTimeout(() => {
      listRef.current?.scrollToEnd({ animated: true });
    }, 80);
    return () => clearTimeout(timer);
  }, [messages, open, pending]);

  const navigateFromChat = (href: string, movieSlug?: string) => {
    if (!navigationRef.isReady()) return;
    setOpen(false);
    const parsed = parseBookingHref(href);
    if (parsed.showtimeId) {
      navigationRef.navigate('SeatMap', { showtimeId: parsed.showtimeId });
      return;
    }
    if (parsed.movieSlug || movieSlug) {
      navigationRef.navigate('MovieDetail', { slug: parsed.movieSlug || movieSlug });
      return;
    }
    if (parsed.list) {
      navigationRef.navigate('MainTabs', { screen: 'MoviesTab' });
    }
  };

  async function send(text: string) {
    const message = text.trim();
    if (!message || pending) return;
    setInput('');
    const history: ChatHistoryItem[] = messages
      .filter((item) => item.id !== 'welcome')
      .slice(-8)
      .map((item) => ({ role: item.role, content: item.text }));
    setMessages((prev) => [...prev, { id: `u-${Date.now()}`, role: 'user', text: message }]);
    setPending(true);
    try {
      const reply = await askChatbot(message, context, history);
      setContext(reply.context ?? {});
      setMessages((prev) => [
        ...prev,
        {
          id: `a-${Date.now()}`,
          role: 'assistant',
          text: reply.reply,
          payload: reply,
        },
      ]);
    } catch (error) {
      const fallback =
        error instanceof ApiError
          ? error.message
          : 'Xin lỗi, mình chưa trả lời được lúc này. Bạn thử lại sau hoặc mở tab Phim nhé.';
      setMessages((prev) => [
        ...prev,
        {
          id: `e-${Date.now()}`,
          role: 'assistant',
          text: fallback,
        },
      ]);
    } finally {
      setPending(false);
    }
  }

  const fabBottom = Math.max(insets.bottom, 8) + (onTabs ? 64 : 16);

  const listData = useMemo(() => messages, [messages]);

  if (hidden) return null;

  return (
    <>
      <TouchableOpacity
        activeOpacity={0.9}
        onPress={() => setOpen(true)}
        style={[styles.fab, { bottom: fabBottom, right: Math.max(insets.right, 16) }]}
        accessibilityLabel="Mở trợ lý đặt vé"
      >
        <MessageCircle color="#061018" size={18} strokeWidth={2.2} />
        <Text style={styles.fabText}>Hỏi suất chiếu</Text>
      </TouchableOpacity>

      <Modal visible={open} transparent animationType="fade" onRequestClose={() => setOpen(false)}>
        <Pressable style={styles.backdrop} onPress={() => setOpen(false)} />
        <KeyboardAvoidingView
          behavior={Platform.OS === 'ios' ? 'padding' : undefined}
          style={styles.modalRoot}
          pointerEvents="box-none"
        >
          <View
            style={[
              styles.panel,
              {
                width: panelWidth,
                height: panelHeight,
                marginBottom: Math.max(insets.bottom, 12) + 8,
                marginRight: Math.max(insets.right, 12),
              },
            ]}
          >
            <View style={styles.header}>
              <View style={styles.headerLeft}>
                <View style={styles.botIcon}>
                  <Bot color={colors.primaryLight} size={18} strokeWidth={2} />
                </View>
                <View style={{ flex: 1, minWidth: 0 }}>
                  <Text style={styles.headerTitle} numberOfLines={1}>
                    CineWave Agent
                  </Text>
                  <Text style={styles.headerSub} numberOfLines={1}>
                    Gemini · suất chiếu · đặt vé
                  </Text>
                </View>
              </View>
              <TouchableOpacity
                onPress={() => setOpen(false)}
                hitSlop={10}
                accessibilityLabel="Đóng chat"
                style={styles.closeBtn}
              >
                <X color={colors.textMuted} size={18} />
              </TouchableOpacity>
            </View>

            <FlatList
              ref={listRef}
              data={listData}
              keyExtractor={(item) => item.id}
              contentContainerStyle={styles.messageList}
              showsVerticalScrollIndicator={false}
              keyboardShouldPersistTaps="handled"
              onContentSizeChange={() => listRef.current?.scrollToEnd({ animated: true })}
              ListFooterComponent={
                pending ? (
                  <View style={[styles.bubble, styles.botBubble, styles.pendingBubble]}>
                    <ActivityIndicator size="small" color={colors.primaryLight} />
                    <Text style={styles.pendingText}>Agent đang suy nghĩ…</Text>
                  </View>
                ) : null
              }
              renderItem={({ item }) => {
                const isUser = item.role === 'user';
                return (
                  <View style={[styles.row, isUser ? styles.rowEnd : styles.rowStart]}>
                    <View style={[styles.bubble, isUser ? styles.userBubble : styles.botBubble]}>
                      <Text style={[styles.bubbleText, isUser && styles.userBubbleText]}>{item.text}</Text>

                      {item.payload?.showtimes && item.payload.showtimes.length > 0 ? (
                        <View style={styles.cardStack}>
                          {item.payload.showtimes.slice(0, 5).map((show) => (
                            <TouchableOpacity
                              key={show.id}
                              activeOpacity={0.85}
                              style={styles.showCard}
                              onPress={() => navigateFromChat(show.bookingHref, show.movieSlug)}
                            >
                              <Ticket color={colors.primaryLight} size={14} strokeWidth={2} />
                              <View style={{ flex: 1, minWidth: 0 }}>
                                <Text style={styles.showTitle} numberOfLines={1}>
                                  {show.movieTitle}
                                </Text>
                                <Text style={styles.showMeta} numberOfLines={1}>
                                  {formatTime(show.startsAt)} · {formatDayShort(show.startsAt)} · {show.cinema}
                                </Text>
                                <Text style={styles.showPrice}>{formatVnd(show.priceBase)} · Đặt vé</Text>
                              </View>
                            </TouchableOpacity>
                          ))}
                        </View>
                      ) : null}

                      {item.payload?.movies &&
                      item.payload.movies.length > 0 &&
                      !item.payload.showtimes?.length ? (
                        <View style={styles.chipWrap}>
                          {item.payload.movies.slice(0, 4).map((movie) => (
                            <TouchableOpacity
                              key={movie.slug}
                              style={styles.movieChip}
                              onPress={() => navigateFromChat(movie.href, movie.slug)}
                            >
                              <Text style={styles.movieChipText} numberOfLines={1}>
                                {movie.title}
                              </Text>
                            </TouchableOpacity>
                          ))}
                        </View>
                      ) : null}

                      {item.payload?.links && item.payload.links.length > 0 ? (
                        <View style={styles.chipWrap}>
                          {item.payload.links.slice(0, 4).map((link) => (
                            <TouchableOpacity
                              key={`${link.href}-${link.label}`}
                              style={[styles.linkChip, link.kind === 'booking' && styles.linkChipBooking]}
                              onPress={() => navigateFromChat(link.href)}
                            >
                              <Text
                                style={[styles.linkChipText, link.kind === 'booking' && styles.linkChipBookingText]}
                                numberOfLines={1}
                              >
                                {link.label}
                              </Text>
                            </TouchableOpacity>
                          ))}
                        </View>
                      ) : null}

                      {item.payload?.quickReplies && item.payload.quickReplies.length > 0 ? (
                        <View style={styles.chipWrap}>
                          {item.payload.quickReplies.slice(0, 4).map((hint) => (
                            <TouchableOpacity
                              key={hint}
                              disabled={pending}
                              style={styles.quickChip}
                              onPress={() => void send(hint)}
                            >
                              <Text style={styles.quickChipText}>{hint}</Text>
                            </TouchableOpacity>
                          ))}
                        </View>
                      ) : null}
                    </View>
                  </View>
                );
              }}
            />

            <View style={[styles.composer, { paddingBottom: Math.max(insets.bottom > 0 ? 4 : 8, 8) }]}>
              <View style={styles.inputRow}>
                <TextInput
                  value={input}
                  onChangeText={setInput}
                  placeholder="Hỏi suất chiếu, thể loại, đặt vé…"
                  placeholderTextColor={colors.textMuted}
                  style={styles.input}
                  editable={!pending}
                  maxLength={500}
                  returnKeyType="send"
                  onSubmitEditing={() => void send(input)}
                />
                <TouchableOpacity
                  style={[styles.sendBtn, (!input.trim() || pending) && styles.sendBtnDisabled]}
                  disabled={!input.trim() || pending}
                  onPress={() => void send(input)}
                  accessibilityLabel="Gửi"
                >
                  <Send color="#061018" size={16} strokeWidth={2.2} />
                </TouchableOpacity>
              </View>
            </View>
          </View>
        </KeyboardAvoidingView>
      </Modal>
    </>
  );
}

const styles = StyleSheet.create({
  fab: {
    position: 'absolute',
    zIndex: 50,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    backgroundColor: colors.primary,
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderRadius: radius.full,
    shadowColor: colors.primary,
    shadowOpacity: 0.35,
    shadowRadius: 10,
    shadowOffset: { width: 0, height: 4 },
    elevation: 6,
  },
  fabText: {
    color: '#061018',
    fontWeight: '800',
    fontSize: 13,
  },
  backdrop: {
    ...StyleSheet.absoluteFill,
    backgroundColor: 'rgba(0,0,0,0.45)',
  },
  modalRoot: {
    flex: 1,
    justifyContent: 'flex-end',
    alignItems: 'flex-end',
  },
  panel: {
    backgroundColor: 'rgba(10, 12, 22, 0.98)',
    borderRadius: radius.xl,
    borderWidth: 1,
    borderColor: 'rgba(255,255,255,0.10)',
    overflow: 'hidden',
    maxWidth: '100%',
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: spacing.md,
    paddingVertical: spacing.md,
    borderBottomWidth: 1,
    borderBottomColor: 'rgba(255,255,255,0.08)',
    backgroundColor: 'rgba(6, 182, 212, 0.10)',
  },
  headerLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 10,
    flex: 1,
    minWidth: 0,
  },
  botIcon: {
    width: 36,
    height: 36,
    borderRadius: 12,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: 'rgba(6, 182, 212, 0.18)',
    borderWidth: 1,
    borderColor: 'rgba(34, 211, 238, 0.28)',
  },
  headerTitle: {
    color: '#fff',
    fontWeight: '800',
    fontSize: 14,
  },
  headerSub: {
    color: colors.textMuted,
    fontSize: 11,
    marginTop: 1,
  },
  closeBtn: {
    padding: 6,
  },
  messageList: {
    paddingHorizontal: spacing.md,
    paddingVertical: spacing.md,
    gap: 10,
  },
  row: {
    width: '100%',
    marginBottom: 10,
  },
  rowStart: {
    alignItems: 'flex-start',
  },
  rowEnd: {
    alignItems: 'flex-end',
  },
  bubble: {
    maxWidth: '92%',
    borderRadius: 16,
    paddingHorizontal: 14,
    paddingVertical: 10,
  },
  userBubble: {
    backgroundColor: colors.primary,
  },
  botBubble: {
    backgroundColor: 'rgba(14, 19, 34, 0.95)',
    borderWidth: 1,
    borderColor: 'rgba(255,255,255,0.10)',
  },
  bubbleText: {
    color: colors.textSecondary,
    fontSize: 13,
    lineHeight: 19,
  },
  userBubbleText: {
    color: '#fff',
    fontWeight: '600',
  },
  pendingBubble: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    alignSelf: 'flex-start',
  },
  pendingText: {
    color: colors.textMuted,
    fontSize: 12,
  },
  cardStack: {
    marginTop: 10,
    gap: 8,
  },
  showCard: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: 8,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: 'rgba(34, 211, 238, 0.22)',
    backgroundColor: 'rgba(6, 182, 212, 0.08)',
    paddingHorizontal: 10,
    paddingVertical: 8,
  },
  showTitle: {
    color: '#fff',
    fontSize: 12,
    fontWeight: '700',
  },
  showMeta: {
    color: colors.textMuted,
    fontSize: 11,
    marginTop: 2,
  },
  showPrice: {
    color: colors.primaryLight,
    fontSize: 11,
    marginTop: 2,
    fontWeight: '600',
  },
  chipWrap: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 6,
    marginTop: 10,
  },
  movieChip: {
    borderRadius: 8,
    borderWidth: 1,
    borderColor: 'rgba(255,255,255,0.12)',
    backgroundColor: 'rgba(255,255,255,0.05)',
    paddingHorizontal: 8,
    paddingVertical: 5,
    maxWidth: '100%',
  },
  movieChipText: {
    color: colors.primaryLight,
    fontSize: 11,
  },
  linkChip: {
    borderRadius: 8,
    borderWidth: 1,
    borderColor: 'rgba(255,255,255,0.14)',
    backgroundColor: 'rgba(255,255,255,0.05)',
    paddingHorizontal: 10,
    paddingVertical: 6,
    maxWidth: '100%',
  },
  linkChipBooking: {
    borderColor: 'transparent',
    backgroundColor: colors.primary,
  },
  linkChipText: {
    color: colors.textSecondary,
    fontSize: 11,
    fontWeight: '700',
  },
  linkChipBookingText: {
    color: '#061018',
  },
  quickChip: {
    borderRadius: radius.full,
    borderWidth: 1,
    borderColor: 'rgba(255,255,255,0.10)',
    backgroundColor: 'rgba(0,0,0,0.22)',
    paddingHorizontal: 10,
    paddingVertical: 6,
  },
  quickChipText: {
    color: colors.textSecondary,
    fontSize: 11,
  },
  composer: {
    borderTopWidth: 1,
    borderTopColor: 'rgba(255,255,255,0.08)',
    paddingHorizontal: spacing.md,
    paddingTop: spacing.sm,
    backgroundColor: 'rgba(0,0,0,0.22)',
  },
  inputRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    borderWidth: 1,
    borderColor: 'rgba(255,255,255,0.10)',
    backgroundColor: 'rgba(14, 19, 34, 0.90)',
    borderRadius: 12,
    paddingLeft: 12,
    paddingRight: 6,
    minHeight: 44,
  },
  input: {
    flex: 1,
    color: '#fff',
    fontSize: 13,
    paddingVertical: Platform.OS === 'ios' ? 10 : 8,
  },
  sendBtn: {
    width: 34,
    height: 34,
    borderRadius: 10,
    backgroundColor: colors.primary,
    alignItems: 'center',
    justifyContent: 'center',
  },
  sendBtnDisabled: {
    opacity: 0.45,
  },
});
