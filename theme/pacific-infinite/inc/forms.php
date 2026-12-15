<?php
/** Enquiry and career forms: validation, spam protection, private storage, email notification. */
if ( ! defined( 'ABSPATH' ) ) { exit; }

define( 'PIT_MAX_UPLOAD', 10 * 1024 * 1024 );

function pit_form_config( $form ) {
	$forms = array(
		'enquiry' => array(
			'subject' => 'Project enquiry',
			'button'  => 'Submit Enquiry',
			'success' => 'Thank you. Your enquiry has been received.',
			'types'   => array( 'pdf', 'dwg', 'dxf', 'ifc', 'zip', 'doc', 'docx' ),
			'fields'  => array(
				'full_name'    => array( 'Full name', 'text', true ),
				'company'      => array( 'Company name', 'text', true ),
				'email'        => array( 'Business email', 'email', true ),
				'phone'        => array( 'Phone number', 'tel', false ),
				'location'     => array( 'State / Country', 'text', true ),
				'project_type' => array( 'Project type', 'select', true, array( 'Industrial', 'Commercial', 'Manufacturing', 'Warehouse', 'Platform / Structure', 'Other' ) ),
				'services'     => array( 'Required services', 'checks', true, array( 'Structural Steel Detailing', '3D Steel Modeling', 'Shop & Erection Drawings', 'BIM Coordination', 'Connection Detailing' ) ),
				'software'     => array( 'Software preference', 'select', false, array( 'Tekla Structures', 'SDS2', 'Other / To Be Discussed' ) ),
				'start_date'   => array( 'Expected project start date', 'date', false ),
				'description'  => array( 'Project description', 'textarea', true ),
				'file'         => array( 'Project file (secure)', 'file', false ),
			),
		),
		'career'  => array(
			'subject' => 'Career application',
			'button'  => 'Submit Profile',
			'success' => 'Thank you. Your profile has been received.',
			'types'   => array( 'pdf', 'doc', 'docx' ),
			'fields'  => array(
				'full_name'  => array( 'Full name', 'text', true ),
				'email'      => array( 'Email', 'email', true ),
				'phone'      => array( 'Phone', 'tel', false ),
				'position'   => array( 'Position of interest', 'select', true, array( 'Tekla Detailer', 'SDS2 Detailer', 'Structural Steel Modeler', 'BIM Coordinator', 'Other' ) ),
				'experience' => array( 'Experience summary', 'textarea', true ),
				'file'       => array( 'Resume', 'file', true ),
				'message'    => array( 'Message', 'textarea', false ),
			),
		),
	);
	return isset( $forms[ $form ] ) ? $forms[ $form ] : null;
}

add_action( 'init', function () {
	register_post_type( 'pit_submission', array(
		'labels'          => array( 'name' => 'Submissions', 'singular_name' => 'Submission' ),
		'public'          => false,
		'show_ui'         => true,
		'menu_icon'       => 'dashicons-email',
		'supports'        => array( 'title' ),
		// Personal data: administrators only.
		'capabilities'    => array(
			'edit_post' => 'manage_options', 'read_post' => 'manage_options', 'delete_post' => 'manage_options',
			'edit_posts' => 'manage_options', 'edit_others_posts' => 'manage_options', 'publish_posts' => 'manage_options',
			'read_private_posts' => 'manage_options', 'delete_posts' => 'manage_options', 'delete_private_posts' => 'manage_options',
			'delete_others_posts' => 'manage_options', 'edit_private_posts' => 'manage_options', 'create_posts' => 'do_not_allow',
		),
		'map_meta_cap'    => false,
	) );
} );

/** Form pages must not be served from a page cache, or their security tokens go stale. */
add_action( 'template_redirect', function () {
	$post = get_post();
	if ( ! is_page() || ! $post || ( ! has_shortcode( $post->post_content, 'pit_contact_form' ) && ! has_shortcode( $post->post_content, 'pit_career_form' ) ) ) { return; }
	if ( ! defined( 'DONOTCACHEPAGE' ) ) { define( 'DONOTCACHEPAGE', true ); }
	do_action( 'litespeed_control_set_nocache', 'pit form' );
	nocache_headers();
	if ( 'POST' === ( isset( $_SERVER['REQUEST_METHOD'] ) ? $_SERVER['REQUEST_METHOD'] : '' ) ) { pit_handle_form(); }
} );

function pit_handle_form() {
	global $pit_form_state;
	// A request larger than post_max_size arrives with no fields at all.
	if ( empty( $_POST ) && isset( $_SERVER['CONTENT_LENGTH'] ) && (int) $_SERVER['CONTENT_LENGTH'] > 0 ) {
		$pit_form_state = array( 'form' => '*', 'errors' => array( 'The attached file is too large for the server. Please share it through a secure link instead.' ), 'values' => array() );
		return;
	}
	$form = isset( $_POST['pit_form'] ) ? sanitize_key( $_POST['pit_form'] ) : '';
	$cfg  = pit_form_config( $form );
	if ( ! $cfg ) { return; }

	$errors = array();
	$values = array();
	foreach ( $cfg['fields'] as $key => $f ) {
		list( $label, $type, $required ) = $f;
		if ( 'file' === $type ) { continue; }
		$raw = isset( $_POST[ 'pit_' . $key ] ) ? wp_unslash( $_POST[ 'pit_' . $key ] ) : '';
		if ( 'checks' === $type ) {
			$v = array_values( array_intersect( $f[3], (array) $raw ) );
		} else {
			$raw = is_string( $raw ) ? $raw : '';
			$v   = 'textarea' === $type ? sanitize_textarea_field( $raw ) : sanitize_text_field( $raw );
			$v   = function_exists( 'mb_substr' ) ? mb_substr( $v, 0, 'textarea' === $type ? 5000 : 200 ) : $v;
			if ( 'select' === $type && $v && ! in_array( $v, $f[3], true ) ) { $v = ''; }
		}
		$values[ $key ] = $v;
		if ( $required && empty( $v ) ) { $errors[] = $label . ' is required.'; }
		if ( 'email' === $type && $v && ! is_email( $v ) ) { $errors[] = 'Enter a valid email address.'; }
	}

	// Spam and abuse checks.
	$nonce = isset( $_POST['pit_nonce'] ) ? sanitize_key( $_POST['pit_nonce'] ) : '';
	if ( ! wp_verify_nonce( $nonce, 'pit_' . $form ) ) { $errors[] = 'Your session expired. Please submit the form again.'; }
	$stamp = explode( '.', sanitize_text_field( wp_unslash( isset( $_POST['pit_stamp'] ) ? $_POST['pit_stamp'] : '' ) ) );
	$valid = 2 === count( $stamp ) && hash_equals( wp_hash( 'pit' . $stamp[0] ), $stamp[1] ) && ( time() - (int) $stamp[0] ) >= 3;
	if ( ! empty( $_POST['pit_website'] ) || ! $valid ) { $errors[] = 'The submission could not be verified. Please wait a few seconds and try again.'; }
	$rate_key = 'pit_rate_' . md5( isset( $_SERVER['REMOTE_ADDR'] ) ? $_SERVER['REMOTE_ADDR'] : '' );
	$count    = (int) get_transient( $rate_key );
	if ( $count >= 5 ) { $errors[] = 'Too many submissions. Please try again in an hour.'; }

	// File validation.
	$upload = isset( $_FILES['pit_file'] ) ? $_FILES['pit_file'] : null;
	$has    = $upload && UPLOAD_ERR_NO_FILE !== (int) $upload['error'];
	$ext    = $has ? strtolower( pathinfo( $upload['name'], PATHINFO_EXTENSION ) ) : '';
	if ( $has && ( UPLOAD_ERR_OK !== (int) $upload['error'] || $upload['size'] > PIT_MAX_UPLOAD ) ) {
		$errors[] = 'The file could not be uploaded. The limit is 10 MB.';
	} elseif ( $has && ! in_array( $ext, $cfg['types'], true ) ) {
		$errors[] = 'Allowed file types: ' . implode( ', ', $cfg['types'] ) . '.';
	} elseif ( ! $has && ! empty( $cfg['fields']['file'][2] ) ) {
		$errors[] = $cfg['fields']['file'][0] . ' is required.';
	}

	$stored = '';
	if ( ! $errors && $has ) {
		$stored = pit_store_file( $upload['tmp_name'] );
		if ( ! $stored ) { $errors[] = 'The file could not be saved. Please share it through a secure link instead.'; }
	}
	if ( $errors ) {
		$pit_form_state = array( 'form' => $form, 'errors' => $errors, 'values' => $values );
		return;
	}
	set_transient( $rate_key, $count + 1, HOUR_IN_SECONDS );

	$lines = array();
	foreach ( $values as $key => $v ) {
		$v = is_array( $v ) ? implode( ', ', $v ) : $v;
		if ( '' !== $v ) { $lines[] = $cfg['fields'][ $key ][0] . ': ' . $v; }
	}
	$id = wp_insert_post( wp_slash( array(
		'post_type'   => 'pit_submission',
		'post_status' => 'private',
		'post_title'  => $cfg['subject'] . ': ' . $values['full_name'],
	) ), true );
	if ( is_wp_error( $id ) ) {
		$pit_form_state = array( 'form' => $form, 'errors' => array( 'Your submission could not be saved. Please try again.' ), 'values' => $values );
		return;
	}
	update_post_meta( $id, '_pit_message', wp_slash( implode( "\n", $lines ) ) );
	if ( $stored ) {
		update_post_meta( $id, '_pit_file', $stored );
		update_post_meta( $id, '_pit_filename', sanitize_file_name( $upload['name'] ) );
		$lines[] = 'Attachment: download it in WordPress under Submissions.';
	}
	$to   = get_theme_mod( 'pit_form_to' ) ? get_theme_mod( 'pit_form_to' ) : get_option( 'admin_email' );
	$sent = wp_mail( $to, '[' . get_bloginfo( 'name' ) . '] ' . $cfg['subject'], implode( "\n", $lines ), array( 'Reply-To: ' . $values['email'] ) );
	update_post_meta( $id, '_pit_mail', $sent ? 'Handed to the mail server for ' . $to : 'EMAIL FAILED - check SMTP setup' );

	wp_safe_redirect( add_query_arg( 'pit_sent', $form, get_permalink() ) . '#pit-' . $form );
	exit;
}

/** Store under a random, non-executable name in a folder closed to the web. */
function pit_private_dir() {
	$up = wp_upload_dir();
	return trailingslashit( $up['basedir'] ) . 'pit-private/';
}

function pit_store_file( $tmp ) {
	$dir = pit_private_dir();
	if ( ! wp_mkdir_p( $dir ) ) { return ''; }
	if ( ! file_exists( $dir . '.htaccess' ) ) {
		file_put_contents( $dir . '.htaccess', "<IfModule mod_authz_core.c>\nRequire all denied\n</IfModule>\n<IfModule !mod_authz_core.c>\nDeny from all\n</IfModule>\n" );
		file_put_contents( $dir . 'index.php', "<?php\n// Silence is golden.\n" );
	}
	$name = bin2hex( random_bytes( 20 ) ) . '.upload';
	return move_uploaded_file( $tmp, $dir . $name ) ? $name : '';
}

function pit_render_form( $form ) {
	global $pit_form_state;
	$cfg   = pit_form_config( $form );
	$state = ( $pit_form_state && in_array( $pit_form_state['form'], array( $form, '*' ), true ) ) ? $pit_form_state : array( 'errors' => array(), 'values' => array() );
	$out   = '<form class="pit-form" id="pit-' . $form . '" method="post" enctype="multipart/form-data" action="' . esc_url( get_permalink() . '#pit-' . $form ) . '">';
	if ( isset( $_GET['pit_sent'] ) && $_GET['pit_sent'] === $form ) {
		$out .= '<p class="pit-msg pit-full" role="status">' . esc_html( $cfg['success'] ) . '</p>';
	}
	if ( $state['errors'] ) {
		$out .= '<div class="pit-msg pit-error pit-full" role="alert">' . implode( '<br>', array_map( 'esc_html', $state['errors'] ) ) . '</div>';
	}
	$stamp = time();
	$out  .= '<input type="hidden" name="pit_form" value="' . esc_attr( $form ) . '">';
	$out  .= '<input type="hidden" name="pit_nonce" value="' . esc_attr( wp_create_nonce( 'pit_' . $form ) ) . '">';
	$out  .= '<input type="hidden" name="pit_stamp" value="' . esc_attr( $stamp . '.' . wp_hash( 'pit' . $stamp ) ) . '">';
	$out  .= '<p class="pit-hp" aria-hidden="true"><label>Leave this empty<input type="text" name="pit_website" tabindex="-1" autocomplete="off"></label></p>';

	foreach ( $cfg['fields'] as $key => $f ) {
		list( $label, $type, $required ) = $f;
		$id    = 'pit-' . $form . '-' . $key;
		$name  = 'pit_' . $key;
		$value = isset( $state['values'][ $key ] ) ? $state['values'][ $key ] : '';
		$req   = $required ? ' required' : '';
		$full  = in_array( $type, array( 'textarea', 'checks', 'file' ), true ) ? ' pit-full' : '';
		$title = esc_html( $label ) . ( $required ? ' *' : '' );
		if ( 'checks' === $type ) {
			$out .= '<div class="pit-field pit-full" role="group" aria-label="' . esc_attr( $label ) . '"><label>' . $title . '</label><div class="pit-checks">';
			foreach ( $f[3] as $o ) {
				$out .= '<label><input type="checkbox" name="' . $name . '[]" value="' . esc_attr( $o ) . '"' . checked( in_array( $o, (array) $value, true ), true, false ) . '> ' . esc_html( $o ) . '</label>';
			}
			$out .= '</div></div>';
			continue;
		}
		$out .= '<p class="pit-field' . $full . '"><label for="' . $id . '">' . $title . '</label>';
		if ( 'textarea' === $type ) {
			$out .= '<textarea id="' . $id . '" name="' . $name . '" rows="5" maxlength="5000"' . $req . '>' . esc_textarea( $value ) . '</textarea>';
		} elseif ( 'select' === $type ) {
			$out .= '<select id="' . $id . '" name="' . $name . '"' . $req . '><option value="">Select</option>';
			foreach ( $f[3] as $o ) { $out .= '<option' . selected( $value, $o, false ) . '>' . esc_html( $o ) . '</option>'; }
			$out .= '</select>';
		} elseif ( 'file' === $type ) {
			$out .= '<input type="file" id="' . $id . '" name="pit_file" accept=".' . implode( ',.', $cfg['types'] ) . '"' . $req . '><span class="pit-help">' . esc_html( strtoupper( implode( ', ', $cfg['types'] ) ) ) . ', up to 10 MB.</span>';
		} else {
			$out .= '<input type="' . $type . '" id="' . $id . '" name="' . $name . '" value="' . esc_attr( $value ) . '" maxlength="200"' . $req . '>';
		}
		$out .= '</p>';
	}
	return $out . '<p class="pit-full"><button class="pit-btn" type="submit">' . esc_html( $cfg['button'] ) . '</button></p></form>';
}
add_shortcode( 'pit_contact_form', function () { return pit_render_form( 'enquiry' ); } );
add_shortcode( 'pit_career_form', function () { return pit_render_form( 'career' ); } );

/* Admin view of submissions and protected download. */
add_action( 'add_meta_boxes_pit_submission', function () {
	add_meta_box( 'pit_detail', 'Submission', function ( $post ) {
		echo '<pre style="white-space:pre-wrap">' . esc_html( get_post_meta( $post->ID, '_pit_message', true ) ) . '</pre>';
		echo '<p><strong>Notification:</strong> ' . esc_html( get_post_meta( $post->ID, '_pit_mail', true ) ) . '</p>';
		if ( get_post_meta( $post->ID, '_pit_file', true ) ) {
			$url = wp_nonce_url( admin_url( 'admin-post.php?action=pit_download&id=' . $post->ID ), 'pit_download_' . $post->ID );
			echo '<p><a class="button" href="' . esc_url( $url ) . '">Download ' . esc_html( get_post_meta( $post->ID, '_pit_filename', true ) ) . '</a></p><p>Scan files from unknown senders before opening them.</p>';
		}
	}, 'pit_submission', 'normal', 'high' );
} );

add_action( 'admin_post_pit_download', function () {
	$id = isset( $_GET['id'] ) ? absint( $_GET['id'] ) : 0;
	if ( ! current_user_can( 'manage_options' ) || ! check_admin_referer( 'pit_download_' . $id ) ) { wp_die( 'Not allowed.' ); }
	$file = basename( (string) get_post_meta( $id, '_pit_file', true ) );
	$path = pit_private_dir() . $file;
	if ( ! $file || ! is_file( $path ) ) { wp_die( 'File not found.' ); }
	nocache_headers();
	header( 'Content-Type: application/octet-stream' );
	header( 'Content-Disposition: attachment; filename="' . sanitize_file_name( get_post_meta( $id, '_pit_filename', true ) ) . '"' );
	header( 'Content-Length: ' . filesize( $path ) );
	readfile( $path );
	exit;
} );

add_action( 'before_delete_post', function ( $id ) {
	$file = basename( (string) get_post_meta( $id, '_pit_file', true ) );
	if ( $file && is_file( pit_private_dir() . $file ) ) { wp_delete_file( pit_private_dir() . $file ); }
} );
