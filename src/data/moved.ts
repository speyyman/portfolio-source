/**
 * Pages that no longer exist on their own. Each address becomes a small stub that sends the reader on.
 * `anchors` maps an old #id to its new place, for ids that moved to a different address or a different
 * id. An id that is not listed goes to `to`. A stub is built only while no finished entry has that slug,
 * so a page can be merged by deleting its file.
 */
export type MovedPage = { to: string; anchors?: Record<string, string> }

export const moved: Record<string, MovedPage> = {
  'conflict-dataset-essay': {
    to: '/work/sudan-conflict/#reading-the-data',
    anchors: { 'plate-1': '/work/sudan-conflict/#plate-6' },
  },
  'appeals-per-person': {
    to: '/work/sudan-funding/#sudan-beside-other-appeals',
    anchors: { 'plate-1': '/work/sudan-funding/#plate-5', 'plate-2': '/work/sudan-funding/#sudan-beside-other-appeals' },
  },
  'ownership-screen': {
    to: '/work/ericsson-due-diligence/#the-companies-under-it',
    anchors: {
      s1: '/work/ericsson-due-diligence/#s11',
      s2: '/work/ericsson-due-diligence/#s12',
      s3: '/work/ericsson-due-diligence/#s13',
      s4: '/work/ericsson-due-diligence/#s14',
      s5: '/work/ericsson-due-diligence/#s6',
      s6: '/work/ericsson-due-diligence/#s15',
      'plate-1': '/work/sanctions-lag/#plate-6',
    },
  },
  'name-matching': {
    to: '/work/sanctions-lag/#matching-names-across-alphabets',
    anchors: { 'plate-1': '/work/sanctions-lag/#plate-4', 'plate-2': '/work/sanctions-lag/#plate-5' },
  },
  'sanctions-list': {
    to: '/work/sanctions-lag/#what-the-us-list-holds',
    anchors: {
      'plate-1': '/work/sanctions-lag/#what-the-us-list-holds',
      'plate-2': '/work/sanctions-lag/#what-the-us-list-holds',
      'plate-3': '/work/sanctions-lag/#what-the-us-list-holds',
    },
  },
}
