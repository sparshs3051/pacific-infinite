<?php
/** Company contact details: Appearance > Customize > Company Details. */
if ( ! defined( 'ABSPATH' ) ) { exit; }

add_action( 'customize_register', function ( $wp ) {
	$wp->add_section( 'pit_company', array( 'title' => 'Company Details', 'priority' => 25, 'description' => 'Empty fields show as "[To be added]" on the website.' ) );
	$fields = array(
		'pit_email'    => array( 'Business email (public)', 'sanitize_email' ),
		'pit_phone'    => array( 'Business phone', 'sanitize_text_field' ),
		'pit_whatsapp' => array( 'WhatsApp number with country code (button stays hidden until set)', 'sanitize_text_field' ),
		'pit_linkedin' => array( 'LinkedIn page URL', 'esc_url_raw' ),
		'pit_address'  => array( 'Office address (optional)', 'sanitize_text_field' ),
		'pit_form_to'  => array( 'Send form submissions to (email). Empty = WordPress admin email', 'sanitize_email' ),
		'pit_ga_id'    => array( 'Google Analytics 4 ID (G-XXXXXXX)', 'sanitize_text_field' ),
	);
	foreach ( $fields as $id => $f ) {
		$wp->add_setting( $id, array( 'sanitize_callback' => $f[1] ) );
		$wp->add_control( $id, array( 'label' => $f[0], 'section' => 'pit_company' ) );
	}
} );

/** Escaped HTML for a contact value, or a visible placeholder. */
function pit_contact_value( $key ) {
	$v = get_theme_mod( 'pit_' . $key );
	if ( ! $v ) { return '<em>[To be added]</em>'; }
	if ( 'email' === $key ) { return '<a href="mailto:' . antispambot( esc_attr( $v ) ) . '">' . antispambot( esc_html( $v ) ) . '</a>'; }
	if ( 'phone' === $key ) { return '<a href="tel:' . esc_attr( preg_replace( '/[^\d+]/', '', $v ) ) . '">' . esc_html( $v ) . '</a>'; }
	if ( 'linkedin' === $key ) { return '<a href="' . esc_url( $v ) . '" target="_blank" rel="noopener">Company page</a>'; }
	return esc_html( $v );
}

add_shortcode( 'pit_contact_details', function () {
	$rows = array(
		'Company'            => esc_html( get_bloginfo( 'name' ) ),
		'Business email'     => pit_contact_value( 'email' ),
		'Business phone'     => pit_contact_value( 'phone' ),
		'Service area'       => 'United States',
		'Business hours'     => 'Monday-Friday, 8:00 AM-5:00 PM CT',
		'LinkedIn'           => pit_contact_value( 'linkedin' ),
	);
	$out = '<ul class="pit-details">';
	foreach ( $rows as $k => $v ) { $out .= '<li><strong>' . esc_html( $k ) . '</strong>' . $v . '</li>'; }
	return $out . '</ul>';
} );

add_shortcode( 'pit_breadcrumbs', function () {
	$out      = '<nav class="pit-crumbs" aria-label="Breadcrumb"><a href="' . esc_url( home_url( '/' ) ) . '">Home</a> <span>&rsaquo;</span> ';
	$slug     = get_post_field( 'post_name', get_the_ID() );
	$services = array( 'structural-steel-detailing', '3d-steel-modeling', 'shop-erection-drawings', 'bim-coordination', 'connection-detailing' );
	if ( in_array( $slug, $services, true ) ) { $out .= '<a href="' . esc_url( pit_url( 'services' ) ) . '">Services</a> <span>&rsaquo;</span> '; }
	return $out . '<span aria-current="page">' . esc_html( get_the_title() ) . '</span></nav>';
} );
