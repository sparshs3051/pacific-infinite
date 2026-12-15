<?php
/** First activation: create pages, menus and reading settings. Existing pages are never overwritten. */
if ( ! defined( 'ABSPATH' ) ) { exit; }

add_action( 'after_switch_theme', function () {
	if ( get_option( 'pit_installed' ) ) { return; }
	$file  = get_template_directory() . '/content/pages.json';
	$pages = json_decode( (string) file_get_contents( $file ), true );
	if ( ! $pages ) { return; }

	update_option( 'blogname', 'Pacific Infinite Technology' );
	update_option( 'blogdescription', 'Structural Steel Detailing & BIM Services' );
	global $wp_rewrite;
	$wp_rewrite->set_permalink_structure( '/%postname%/' );

	// Create empty pages first so that links between them resolve.
	$ids   = array();
	$fresh = array();
	foreach ( $pages as $pg ) {
		$existing = get_page_by_path( $pg['slug'] );
		if ( $existing && 'publish' === $existing->post_status ) { $ids[ $pg['slug'] ] = $existing->ID; continue; }
		// WordPress ships a draft "Privacy Policy" page that would otherwise take the slug.
		if ( $existing && 'privacy-policy' === $pg['slug'] ) { wp_trash_post( $existing->ID ); }
		$ids[ $pg['slug'] ]   = wp_insert_post( wp_slash( array( 'post_type' => 'page', 'post_status' => 'publish', 'post_title' => $pg['title'], 'post_name' => $pg['slug'] ) ) );
		$fresh[ $pg['slug'] ] = true;
	}
	update_option( 'show_on_front', 'page' );
	update_option( 'page_on_front', $ids['home'] );
	update_option( 'wp_page_for_privacy_policy', $ids['privacy-policy'] );

	// Block markup is shipped with the theme; keep KSES from altering it on import.
	$had_kses = has_filter( 'content_save_pre', 'wp_filter_post_kses' );
	kses_remove_filters();
	foreach ( $pages as $pg ) {
		if ( empty( $fresh[ $pg['slug'] ] ) ) { continue; }
		$content = str_replace( '{{THEME}}', get_template_directory_uri(), $pg['content'] );
		$content = preg_replace_callback( '/\{\{URL:([a-z0-9-]+)\}\}/', function ( $m ) use ( $ids ) {
			return 'home' === $m[1] ? home_url( '/' ) : get_permalink( $ids[ $m[1] ] );
		}, $content );
		$id = $ids[ $pg['slug'] ];
		wp_update_post( wp_slash( array( 'ID' => $id, 'post_content' => $content ) ) );
		foreach ( array( '_pit_title' => 'seo_title', '_pit_desc' => 'desc', 'rank_math_title' => 'seo_title', 'rank_math_description' => 'desc', 'rank_math_focus_keyword' => 'keyword' ) as $meta => $key ) {
			if ( ! empty( $pg[ $key ] ) ) { update_post_meta( $id, $meta, wp_slash( $pg[ $key ] ) ); }
		}
	}
	if ( $had_kses ) { kses_init_filters(); }

	$labels = wp_list_pluck( $pages, 'menu', 'slug' );
	$make   = function ( $name, $slugs ) use ( $ids, $labels ) {
		$menu = wp_create_nav_menu( $name );
		if ( is_wp_error( $menu ) ) { return 0; }
		$add = function ( $slug, $parent = 0 ) use ( $menu, $ids, $labels ) {
			return wp_update_nav_menu_item( $menu, 0, wp_slash( array( 'menu-item-title' => $labels[ $slug ], 'menu-item-object' => 'page', 'menu-item-object-id' => $ids[ $slug ], 'menu-item-type' => 'post_type', 'menu-item-status' => 'publish', 'menu-item-parent-id' => $parent ) ) );
		};
		foreach ( $slugs as $slug ) {
			$item = $add( $slug );
			if ( 'services' === $slug && 'Main navigation' === $name ) {
				foreach ( array( 'structural-steel-detailing', '3d-steel-modeling', 'shop-erection-drawings', 'bim-coordination', 'connection-detailing' ) as $child ) { $add( $child, $item ); }
			}
		}
		return $menu;
	};
	$locations            = (array) get_theme_mod( 'nav_menu_locations' );
	$locations['primary'] = $make( 'Main navigation', array( 'home', 'about-us', 'services', 'technology', 'industries', 'projects', 'quality-assurance', 'careers', 'contact-us' ) );
	$locations['footer']  = $make( 'Footer quick links', array( 'about-us', 'technology', 'industries', 'projects', 'quality-assurance', 'careers' ) );
	set_theme_mod( 'nav_menu_locations', $locations );

	foreach ( pit_sectors() as $slug => $label ) {
		if ( ! term_exists( $slug, 'pit_sector' ) ) { wp_insert_term( $label, 'pit_sector', array( 'slug' => $slug ) ); }
	}
	update_option( 'pit_installed', PIT_VERSION );
	flush_rewrite_rules();
} );
