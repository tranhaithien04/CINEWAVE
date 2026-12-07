import React, { useMemo, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TextInput,
  ScrollView,
  TouchableOpacity,
  FlatList,
  useWindowDimensions,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useNavigation } from '@react-navigation/native';
import { useCatalog } from '../context/catalog-context';
import { AgeRating, AGE_RATINGS } from '../types';
import { colors, radius, spacing } from '../constants/theme';
import { MovieCard } from '../components/MovieCard';

const RATING_LABELS: Record<AgeRating | 'ALL', string> = {
  ALL: 'Tất cả độ tuổi',
  P: 'P · Mọi lứa tuổi',
  K: 'K · Dưới 13',
  T13: 'T13 · Từ 13',
  T16: 'T16 · Từ 16',
  T18: 'T18 · 18+',
};

export function MoviesScreen() {
  const navigation = useNavigation<any>();
  const { movies, loading } = useCatalog();
  const { width } = useWindowDimensions();

  const [query, setQuery] = useState('');
  const [selectedRating, setSelectedRating] = useState<AgeRating | 'ALL'>('ALL');
  const [selectedGenre, setSelectedGenre] = useState<string | 'ALL'>('ALL');

  const horizontalPad = spacing.lg;
  const gap = spacing.md;
  const columns = width >= 1024 ? 4 : width >= 650 ? 3 : 2;
  const cardWidth = (width - horizontalPad * 2 - gap * (columns - 1)) / columns;

  const genres = useMemo(() => {
    const counts = new Map<string, number>();
    for (const movie of movies) {
      for (const item of movie.genres) {
        const name = item.trim();
        if (!name) continue;
        counts.set(name, (counts.get(name) ?? 0) + 1);
      }
    }
    return [...counts.entries()]
      .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], 'vi'))
      .map(([name]) => name);
  }, [movies]);

  const filteredMovies = useMemo(() => {
    const needle = query.trim().toLowerCase();
    return movies.filter((m) => {
      const matchRating = selectedRating === 'ALL' || m.rating === selectedRating;
      const matchGenre = selectedGenre === 'ALL' || m.genres.some((g) => g === selectedGenre);
      const matchQuery =
        !needle ||
        m.title.toLowerCase().includes(needle) ||
        m.genres.some((g) => g.toLowerCase().includes(needle));
      return matchRating && matchGenre && matchQuery;
    });
  }, [movies, query, selectedRating, selectedGenre]);

  const ratingOptions: Array<AgeRating | 'ALL'> = ['ALL', ...AGE_RATINGS];

  return (
    <SafeAreaView style={styles.safeArea} edges={['top']}>
      <View style={styles.container}>
        <View style={styles.header}>
          <Text style={styles.eyebrow}>IMAX CATALOG</Text>
          <Text style={styles.title}>Danh Sách Phim</Text>
          <Text style={styles.subtitle}>
            Hiển thị <Text style={styles.count}>{filteredMovies.length}</Text> tác phẩm điện ảnh.
          </Text>

          <View style={styles.searchBox}>
            <Text style={styles.searchIcon}>🔍</Text>
            <TextInput
              value={query}
              onChangeText={setQuery}
              placeholder="Tìm kiếm phim, thể loại..."
              placeholderTextColor={colors.textMuted}
              style={styles.searchInput}
              returnKeyType="search"
            />
            {query.length > 0 ? (
              <TouchableOpacity onPress={() => setQuery('')} hitSlop={8}>
                <Text style={styles.clearIcon}>✕</Text>
              </TouchableOpacity>
            ) : null}
          </View>
        </View>

        <View style={styles.filterBlock}>
          <Text style={styles.filterLabel}>Độ tuổi</Text>
          <ScrollView
            horizontal
            showsHorizontalScrollIndicator={false}
            contentContainerStyle={styles.filterScroll}
          >
            {ratingOptions.map((rating) => {
              const active = selectedRating === rating;
              return (
                <TouchableOpacity
                  key={rating}
                  activeOpacity={0.8}
                  onPress={() => setSelectedRating(rating)}
                  style={[styles.filterPill, active && styles.filterPillActive]}
                >
                  <Text style={[styles.filterText, active && styles.filterTextActive]}>
                    {RATING_LABELS[rating]}
                  </Text>
                </TouchableOpacity>
              );
            })}
          </ScrollView>
        </View>

        {genres.length > 0 ? (
          <View style={styles.filterBlock}>
            <Text style={styles.filterLabel}>Thể loại</Text>
            <ScrollView
              horizontal
              showsHorizontalScrollIndicator={false}
              contentContainerStyle={styles.filterScroll}
            >
              <TouchableOpacity
                activeOpacity={0.8}
                onPress={() => setSelectedGenre('ALL')}
                style={[
                  styles.filterPill,
                  styles.genrePill,
                  selectedGenre === 'ALL' && styles.genrePillActive,
                ]}
              >
                <Text
                  style={[
                    styles.filterText,
                    selectedGenre === 'ALL' && styles.genreTextActive,
                  ]}
                >
                  Tất cả thể loại
                </Text>
              </TouchableOpacity>
              {genres.map((genre) => {
                const active = selectedGenre === genre;
                return (
                  <TouchableOpacity
                    key={genre}
                    activeOpacity={0.8}
                    onPress={() => setSelectedGenre(genre)}
                    style={[styles.filterPill, styles.genrePill, active && styles.genrePillActive]}
                  >
                    <Text style={[styles.filterText, active && styles.genreTextActive]}>{genre}</Text>
                  </TouchableOpacity>
                );
              })}
            </ScrollView>
          </View>
        ) : null}

        <FlatList
          key={`cols-${columns}`}
          data={filteredMovies}
          keyExtractor={(item) => item.id}
          numColumns={columns}
          contentContainerStyle={[
            styles.gridContainer,
            { paddingHorizontal: horizontalPad, paddingBottom: 120 },
          ]}
          columnWrapperStyle={columns > 1 ? [styles.gridRow, { gap }] : undefined}
          showsVerticalScrollIndicator={false}
          keyboardShouldPersistTaps="handled"
          renderItem={({ item }) => (
            <MovieCard
              movie={item}
              width={cardWidth}
              onPress={() => navigation.navigate('MovieDetail', { slug: item.slug })}
            />
          )}
          ListEmptyComponent={
            <View style={styles.emptyContainer}>
              <Text style={styles.emptyIcon}>{loading ? '⏳' : '🎬'}</Text>
              <Text style={styles.emptyTitle}>
                {loading ? 'Đang tải phim…' : 'Không tìm thấy phim'}
              </Text>
              <Text style={styles.emptySub}>
                {loading
                  ? 'Vui lòng chờ trong giây lát.'
                  : 'Thử đổi bộ lọc độ tuổi, thể loại hoặc từ khóa tìm kiếm.'}
              </Text>
            </View>
          }
        />
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safeArea: {
    flex: 1,
    backgroundColor: colors.background,
  },
  container: {
    flex: 1,
  },
  header: {
    paddingHorizontal: spacing.lg,
    paddingTop: spacing.md,
    paddingBottom: spacing.sm,
  },
  eyebrow: {
    fontSize: 10,
    fontWeight: '800',
    letterSpacing: 1.5,
    color: colors.primaryLight,
  },
  title: {
    fontSize: 24,
    fontWeight: '900',
    color: '#ffffff',
    marginTop: 2,
  },
  subtitle: {
    fontSize: 12,
    color: colors.textSecondary,
    marginTop: 2,
    marginBottom: spacing.md,
  },
  count: {
    color: colors.primaryLight,
    fontWeight: '800',
  },
  searchBox: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'rgba(14, 19, 34, 0.90)',
    borderColor: 'rgba(255, 255, 255, 0.10)',
    borderWidth: 1,
    borderRadius: radius.md,
    paddingHorizontal: spacing.md,
    minHeight: 44,
  },
  searchIcon: {
    fontSize: 14,
    marginRight: spacing.sm,
  },
  searchInput: {
    flex: 1,
    color: '#ffffff',
    fontSize: 13,
    paddingVertical: 10,
  },
  clearIcon: {
    color: colors.textMuted,
    fontSize: 14,
    padding: 4,
  },
  filterBlock: {
    marginBottom: spacing.sm,
  },
  filterLabel: {
    fontSize: 10,
    fontWeight: '800',
    letterSpacing: 1.2,
    color: colors.textMuted,
    textTransform: 'uppercase',
    paddingHorizontal: spacing.lg,
    marginBottom: 6,
  },
  filterScroll: {
    paddingHorizontal: spacing.lg,
    gap: 8,
  },
  filterPill: {
    paddingHorizontal: 14,
    paddingVertical: 7,
    borderRadius: radius.md,
    backgroundColor: 'rgba(14, 19, 34, 0.70)',
    borderColor: 'rgba(255, 255, 255, 0.08)',
    borderWidth: 1,
  },
  filterPillActive: {
    backgroundColor: colors.primary,
    borderColor: colors.primaryLight,
    shadowColor: colors.primary,
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.45,
    shadowRadius: 6,
    elevation: 3,
  },
  genrePill: {
    backgroundColor: 'rgba(15, 118, 110, 0.12)',
    borderColor: 'rgba(45, 212, 191, 0.22)',
  },
  genrePillActive: {
    backgroundColor: '#2dd4bf',
    borderColor: '#5eead4',
    shadowColor: '#14b8a6',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.4,
    shadowRadius: 6,
    elevation: 3,
  },
  filterText: {
    fontSize: 11,
    fontWeight: '700',
    color: colors.textSecondary,
  },
  filterTextActive: {
    color: '#06070d',
  },
  genreTextActive: {
    color: '#042f2e',
    fontWeight: '800',
  },
  gridContainer: {
    paddingTop: spacing.sm,
  },
  gridRow: {
    justifyContent: 'flex-start',
    marginBottom: spacing.md,
  },
  emptyContainer: {
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 60,
  },
  emptyIcon: {
    fontSize: 48,
    marginBottom: spacing.sm,
  },
  emptyTitle: {
    fontSize: 16,
    fontWeight: '800',
    color: '#ffffff',
  },
  emptySub: {
    fontSize: 12,
    color: colors.textMuted,
    marginTop: 4,
    textAlign: 'center',
    paddingHorizontal: 40,
  },
});
