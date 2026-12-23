// 책의 쪽수 어림(책장 두께, 3D 책 더미 두께에 쓴다). 3D와 무관하다.
export function pagesOf(book) {
  if (book.format === 'pdf') return book.numPages || 0;
  let han = 0, n = 0;
  out: for (const ch of book.chapters || []) for (const bl of ch.blocks || []) {
    for (const c of bl.text || '') if (c > ' ') { n++; if ((c >= '가' && c <= '힣') || (c >= '一' && c <= '鿿') || (c >= '぀' && c <= 'ヿ')) han++; }
    if (n > 20000) break out;
  }
  const imgs = Object.keys(book.images || {}).length;
  return Math.max(1, Math.round((book.length || 0) / (n && han / n > 0.3 ? 700 : 1800) + imgs * 0.5));
}
// 쪽수를 모르는 예전 책: 파일 크기로 어림한다
export const estimatePages = (b) => (b.pages > 0 ? b.pages : (b.size || 4e5) / (b.format === 'pdf' ? 60000 : b.format === 'txt' ? 2000 : 2600));
